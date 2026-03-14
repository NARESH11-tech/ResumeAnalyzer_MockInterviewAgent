# app.py
import streamlit as st

from src.pdf_utils import pdf_file_to_text
from src.pipeline.resume_parser import parse_resume_text
from src.pipeline.jd_parser import parse_jd_text
from src.pipeline.matcher import match_resume_to_jd
from src.pipeline.skill_gap import analyze_skill_gaps
from src.pipeline.interview import generate_interview_questions, evaluate_single_answer
from src.schemas import MatchResult, EvaluationResult


def run_analysis(resume_file, jd_file):
    # 1. Extract text from PDFs
    with st.spinner("Extracting text from PDF files..."):
        resume_text = pdf_file_to_text(resume_file)
        jd_text = pdf_file_to_text(jd_file)

    # 2. Parse resume
    with st.spinner("Parsing resume..."):
        resume_structured = parse_resume_text(resume_text)

    # 3. Parse JD
    with st.spinner("Parsing job description..."):
        jd_requirements = parse_jd_text(jd_text)

    # 4. Match + ATS score
    with st.spinner("Computing ATS match..."):
        match_result = match_resume_to_jd(resume_structured, jd_requirements)

    # 5. Skill gap analysis
    with st.spinner("Analyzing skill gaps..."):
        skill_gap_analysis = analyze_skill_gaps(
            match_result=match_result.model_dump(),
            jd_requirements=jd_requirements,
        )

    # Store everything
    st.session_state["analysis"] = {
        "resume_text": resume_text,
        "jd_text": jd_text,
        "resume_structured": resume_structured,
        "jd_requirements": jd_requirements,
        "match_result": match_result,
        "skill_gap_analysis": skill_gap_analysis,
    }
    # Reset interview state
    st.session_state["interview_started"] = False
    st.session_state["questions"] = []
    st.session_state["answers"] = []
    st.session_state["evaluations"] = []
    st.session_state["current_q_idx"] = 0


def show_analysis():
    analysis = st.session_state.get("analysis")
    if not analysis:
        return

    resume_structured = analysis["resume_structured"]
    match_result: MatchResult = analysis["match_result"]
    skill_gap = analysis["skill_gap_analysis"]

    st.subheader("ATS Match Overview")

    col1, col2 = st.columns(2)
    with col1:
        st.metric("ATS Score", f"{match_result.match_score}%")
        st.write("**Matched Skills:**")
        st.write(", ".join(match_result.matched_skills) or "-")
        st.write("**Missing Skills:**")
        st.write(", ".join(match_result.missing_skills) or "-")

    with col2:
        st.write("**Summary**")
        st.write(match_result.summary)

    st.markdown("---")
    st.subheader("Skill Gap Analysis")

    st.write("**Missing Skills (LLM-augmented):**")
    st.write(", ".join(skill_gap.get("missing_skills", [])) or "-")

    st.write("**Recommendations:**")
    for rec in skill_gap.get("recommendations", []):
        st.markdown(f"- {rec}")

    st.markdown("---")
    st.subheader("Resume Snapshot")

    name = resume_structured.get("name") or "Unknown"
    exp = resume_structured.get("total_experience_years")
    st.write(f"**Name:** {name}")
    if exp is not None:
        st.write(f"**Total Experience:** {exp} years")

    if resume_structured.get("tech_stack"):
        st.write("**Tech Stack:** " + ", ".join(resume_structured["tech_stack"]))
    if resume_structured.get("technical_skills"):
        st.write("**Technical Skills:** " + ", ".join(resume_structured["technical_skills"]))
    if resume_structured.get("domains"):
        st.write("**Domains:** " + ", ".join(resume_structured["domains"]))


def run_mock_interview():
    analysis = st.session_state.get("analysis")
    if not analysis:
        return

    match_result: MatchResult = analysis["match_result"]
    skill_gap = analysis["skill_gap_analysis"]

    st.markdown("---")
    st.header("Mock Technical Interview")

    # Start button
    if not st.session_state.get("interview_started", False):
        if st.button("Start Mock Interview"):
            questions = generate_interview_questions(
                ats_score=match_result.match_score,
                match_result=match_result,
                skill_gap_analysis=skill_gap,
            )
            st.session_state["interview_started"] = True
            st.session_state["questions"] = questions
            st.session_state["answers"] = []
            st.session_state["evaluations"] = []
            st.session_state["current_q_idx"] = 0
        return

    questions = st.session_state.get("questions", [])
    idx = st.session_state.get("current_q_idx", 0)

    if idx < len(questions):
        question = questions[idx]
        st.write(f"**Question {idx + 1}:** {question}")

        answer = st.text_area(
            "Your answer",
            key=f"answer_input_{idx}",
            height=120,
        )

        if st.button("Submit Answer", key=f"submit_answer_{idx}"):
            if not answer.strip():
                st.warning("Please type an answer before submitting.")
            else:
                with st.spinner("Evaluating your answer..."):
                    evaluation: EvaluationResult = evaluate_single_answer(question, answer)

                st.session_state["answers"].append(answer)
                st.session_state["evaluations"].append(evaluation)
                st.session_state["current_q_idx"] = idx + 1

                st.experimental_rerun()
    else:
        # Interview finished: show summary
        evaluations: list[EvaluationResult] = st.session_state.get("evaluations", [])
        if evaluations:
            avg_score = sum(ev.score for ev in evaluations) / len(evaluations)
        else:
            avg_score = 0.0

        st.success(f"Mock interview finished. Final average score: {avg_score:.1f} / 10")

        for i, (q, ans, ev) in enumerate(
            zip(
                st.session_state["questions"],
                st.session_state["answers"],
                evaluations,
            ),
            start=1,
        ):
            with st.expander(f"Q{i}: {q}  (Score: {ev.score}/10)"):
                st.markdown(f"**Your answer:**\n\n{ans}")
                st.markdown("**Strengths:**")
                for s in ev.strengths:
                    st.markdown(f"- {s}")
                st.markdown("**Weaknesses:**")
                for w in ev.weaknesses:
                    st.markdown(f"- {w}")
                st.markdown("**Improvement Tips:**")
                for tip in ev.improvement_tips:
                    st.markdown(f"- {tip}")

        if st.button("Restart Interview"):
            st.session_state["interview_started"] = False
            st.session_state["questions"] = []
            st.session_state["answers"] = []
            st.session_state["evaluations"] = []
            st.session_state["current_q_idx"] = 0
            st.experimental_rerun()


def main():
    st.set_page_config(
        page_title="ATS Resume & Mock Interview Assistant",
        page_icon="📄",
        layout="wide",
    )

    st.title("ATS Resume & Mock Interview Assistant")

    st.sidebar.header("1. Upload your files")

    resume_file = st.sidebar.file_uploader(
        "Upload your Resume (PDF)",
        type=["pdf"],
        key="resume_file",
    )
    jd_file = st.sidebar.file_uploader(
        "Upload Job Description (PDF)",
        type=["pdf"],
        key="jd_file",
    )

    if st.sidebar.button(
        "Run Analysis",
        type="primary",
        disabled=not (resume_file and jd_file),
    ):
        if not resume_file or not jd_file:
            st.warning("Please upload both resume and job description.")
        else:
            run_analysis(resume_file, jd_file)

    # Main body
    show_analysis()
    run_mock_interview()


if __name__ == "__main__":
    main()