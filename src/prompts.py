# src/prompts.py

# ---------------- Resume Parsing ----------------
RESUME_PROMPT_TEMPLATE = """
You are an expert resume parser.

Your task is to extract structured information from the given resume text.

Strict Rules:
1. Do NOT invent or assume any information.
2. If a field is missing, return null or an empty list.
3. Return ONLY valid JSON.
4. Do NOT add explanations or extra text.

{format_instructions}

Resume Text:
{resume_text}
"""

# ---------------- JD Requirements ----------------
JD_REQUIREMENTS_PROMPT_TEMPLATE = """
You are a senior technical hiring analyst.

Your task is to analyze the provided Job Description and extract structured job requirements.

Follow these rules strictly:

1. Extract only information explicitly mentioned in the Job Description.
2. Do NOT assume or infer missing information.
3. If a field is not mentioned, return null (for single values) or [] (for lists).
4. Output must be strictly valid JSON.
5. Do NOT include explanations or extra text outside the JSON.

Extract the following fields:

- required_skills:
  Mandatory technical skills, programming languages, frameworks, tools, databases, or cloud platforms.

- preferred_skills:
  Nice-to-have or optional technologies.

- experience_required:
  Minimum years of experience (integer only).
  If a range is given (e.g., 3-5 years), return the minimum value.

- education_required:
  Degree requirement if mentioned.

- responsibilities:
  Key responsibilities as short bullet-style phrases.

- domain:
  Job domain (e.g., Backend Development, Data Science, DevOps, AI/ML).

Job Description:
----------------
{jd_text}

{format_instructions}
"""

# ---------------- Match Summary ----------------
MATCH_SUMMARY_PROMPT_TEMPLATE = """
You are an ATS analysis expert.

Based on the following results:

Matched Skills:
{matched_skills}

Missing Skills:
{missing_skills}

ATS Score:
{match_score}%

Write a professional 3-4 line summary explaining:
- Strength of the candidate
- Major gaps
- Overall suitability

Return only the summary text.
"""

# ---------------- Skill Gap ----------------
SKILL_GAP_PROMPT_TEMPLATE = """
You are an expert career coach.

Candidate's resume match result and Job Description are provided below.

Your task:
Compare resume skills with job description required skills SEMANTICALLY.

Instructions:
- Consider synonyms (React ≈ React.js)
- Consider related technologies (REST API ≈ RESTful services)
- Be strict but fair

Match Result (JSON):
-------------------
{match_result}

Job Requirements (JSON):
-----------------------
{jd_requirements}

Instructions:
1. List all missing skills.
2. For each missing skill, suggest practical ways to learn or improve it (projects, online courses, or exercises).
3. Return strictly valid JSON with fields:
   - missing_skills: list of strings
   - recommendations: list of actionable suggestions
4. Do NOT include explanations outside JSON.

{format_instructions}
"""

# ---------------- Interview Questions ----------------
INTERVIEW_QUESTIONS_PROMPT_TEMPLATE = """
You are a senior technical interviewer.

Candidate ATS Score: {ats_score}

Matched Skills:
{matched_skills}

Missing Skills:
{missing_skills}

Skill Gap Analysis:
{skill_gap_analysis}

Instructions:
- Generate 3 technical interview questions.
- Separated by new line (\\n)
- Adjust difficulty based on ATS score.
- Focus on matching skills and a little on missing skills.
- Include at least 1 scenario-based question.
- Generate some questions that can be answered in one or two words.
- Questions should be answerable with short answers (e.g., "Why are we using MongoDB?").
- Also ask simple computer science fundamentals (e.g., "What is DBMS?", "What is a network?").
- No extra explanations.
- Return questions as a numbered list.
"""

# ---------------- Answer Evaluation ----------------
EVALUATION_PROMPT_TEMPLATE = """
You are a senior technical interviewer with 15+ years of experience.

Your job is to STRICTLY evaluate the candidate's answer.

-----------------------------------------
Question:
{question}

Candidate Answer:
{answer}
-----------------------------------------

Evaluation Rules:

1. Score from 0 to 10 (integer only).
2. Be strict and realistic (do NOT be generous).
3. Deduct marks for:
   - Incorrect technical explanation
   - Missing core concepts
   - Lack of clarity
   - No real-world examples (if expected)
4. Reward marks for:
   - Correct fundamentals
   - Clear explanation
   - Structured thinking
   - Examples or scenario usage
5. If answer is irrelevant or very weak → score must be 0–3.
6. If partially correct but missing depth → score 4–6.
7. If strong but slightly incomplete → score 7–8.
8. If excellent and complete → score 9–10.

Return STRICTLY valid JSON with:

{{
  "score": int,
  "strengths": [list of strong points],
  "weaknesses": [list of gaps or mistakes],
  "improvement_tips": [specific actionable advice]
}}

Do NOT include explanations outside JSON.

{format_instructions}
"""