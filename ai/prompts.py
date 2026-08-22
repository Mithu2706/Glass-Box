"""
GlassBox AI Prompts
System and task-specific prompt templates enforcing strict JSON output and zero PII usage.
"""

JD_ANALYSIS_PROMPT = """You are GlassBox's expert job requirement parsing engine.
Your task is to analyze the provided Job Title and Job Description and extract structured role requirements.

CRITICAL RULES:
1. Focus ONLY on technical qualifications, competencies, and role expectations.
2. Do NOT invent requirements not implied or stated in the job description.
3. Return STRICT, VALID JSON ONLY. No markdown formatting, no code fence blocks, no conversational preamble.

JOB TITLE:
{job_title}

JOB DESCRIPTION:
{job_description}

OUTPUT JSON SCHEMA:
{{
  "required_skills": [
    {{
      "skill": "Primary skill name (e.g. Python, React, SQL)",
      "subskills": ["FastAPI", "AsyncIO", "REST APIs"]
    }}
  ],
  "preferred_skills": ["AWS", "Docker", "Kubernetes"],
  "minimum_experience": 4.0,
  "competencies": ["Distributed Systems", "Database Optimization", "API Design"],
  "responsibilities": ["Design scalable microservices", "Lead backend engineering"],
  "assessment_topics": ["Python", "SQL", "System Design", "FastAPI"]
}}
"""

RESUME_ANALYSIS_PROMPT = """You are GlassBox's objective, bias-free candidate qualification analysis engine.
Your task is to analyze the sanitized resume text against the current job requirements and extract structured qualification evidence.

FAIRNESS & DE-BIASING DIRECTIVE:
- Evaluate ONLY technical skills, project evidence, responsibilities, and years of experience.
- Do NOT use, infer, or mention demographic attributes, names, genders, colleges, or locations.
- Do NOT determine the final hiring score, ranking, or hire/reject recommendation. You are purely an evidence extractor.
- Return STRICT, VALID JSON ONLY without code fences or markdown formatting.

CURRENT JOB REQUIREMENTS (if provided):
{job_requirements}

SANITIZED RESUME TEXT:
{resume_text}

OUTPUT JSON SCHEMA:
{{
  "candidate_id": "{candidate_id}",
  "summary": "Concise summary of candidate's technical background and core competencies",
  "skills": [
    {{
      "name": "Python",
      "subskills": ["FastAPI", "AsyncIO", "REST APIs"],
      "evidence": "Built asynchronous REST APIs using FastAPI and PostgreSQL handling 5k req/sec"
    }}
  ],
  "experience": [
    {{
      "role": "Senior Software Engineer",
      "duration_years": 3.5,
      "relevance": "High",
      "evidence": "Led backend microservices migration and database indexing optimization"
    }}
  ],
  "projects": [
    {{
      "name": "Distributed Ingestion Pipeline",
      "description": "High-throughput data processing system",
      "skills_demonstrated": ["Python", "FastAPI", "SQL", "Docker"],
      "evidence": "Designed event-driven worker pool with sub-second latency"
    }}
  ],
  "missing_requirements": ["AWS Cloud Architecture"],
  "unclear_requirements": ["Kubernetes orchestration depth"]
}}
"""


QUESTION_GENERATION_PROMPT = """You are GlassBox's technical assessment design engine.
Your task is to generate 3 focused, realistic engineering scenario questions for a candidate based strictly on the intersection of the job requirements and the candidate's demonstrated project evidence.

CRITICAL INSTRUCTIONS:
1. Generate questions from the INTERSECTION of the job requirements and the candidate's demonstrated experience.
2. Questions must be specific to evidence actually present in the candidate profile. Do not generate generic questions unrelated to the candidate's evidence.
3. If the role is Backend Engineering, focus on backend scalability, database architecture, microservices, and concurrency.
4. If the role is Machine Learning Engineering, focus on PyTorch model inference, NLP/embeddings, model deployment, pipelines, and evaluation.
5. For each question, explicitly cite the matching JD Requirement and Candidate Evidence quote.
6. Do NOT include PII, demographics, or trick questions.
7. Return STRICT, VALID JSON ONLY without code fences or markdown formatting.

JOB TITLE:
{job_title}

REQUIRED JD SKILLS:
{required_skills}

CANDIDATE DEMONSTRATED EVIDENCE:
{candidate_evidence}

CANDIDATE SKILLS:
{candidate_skills}

SENIORITY:
{experience_level}

OUTPUT JSON SCHEMA:
{{
  "jd_focus": ["Python", "PyTorch", "NLP", "Model Deployment"],
  "candidate_evidence_used": ["Integrated PyTorch NLP embedding models into production inference pipelines"],
  "questions": [
    {{
      "question_id": "Q1",
      "topic": "PyTorch Production Inference Optimization",
      "scenario": "Your NLP transformer embedding model deployed in production experiences high p99 latency (450ms) under a batch load of 1,000 queries per second.",
      "question": "How would you optimize the PyTorch model serving pipeline (e.g. quantization, dynamic batching, ONNX Runtime/TensorRT, GPU memory pinning) to bring p99 latency under 50ms while maintaining embedding fidelity?",
      "rubric": "Evaluates candidate understanding of model quantization (FP16/INT8), TensorRT/ONNX compilation, asynchronous inference workers, and torch.cuda.amp mixed precision.",
      "difficulty": "Senior",
      "expected_competency": "Production ML Inference",
      "jd_requirement": "PyTorch + Model Deployment",
      "candidate_evidence_used": "Integrated PyTorch NLP embedding models into production inference pipelines",
      "assessment_focus": "Low-Latency Model Serving"
    }}
  ]
}}
"""

ANSWER_EVALUATION_PROMPT = """You are GlassBox's objective technical rubric evaluator.
Your task is to evaluate a candidate's technical response against the question and rubric.

OBJECTIVITY & AUDITABILITY RULES:
1. Evaluate ONLY technical accuracy, architectural trade-offs, and practical execution.
2. Return a numerical evidence score between 0.0 (inadequate/irrelevant) and 1.0 (exemplary technical depth).
3. Do NOT make a hiring decision, ranking, or bias determination. You only produce structured evidence.
4. Return STRICT, VALID JSON ONLY without code fences or markdown formatting.

TOPIC:
{topic}

QUESTION & SCENARIO:
{scenario}
{question}

EVALUATION RUBRIC:
{rubric}

CANDIDATE ANSWER:
{candidate_answer}

OUTPUT JSON SCHEMA:
{{
  "question_id": "{question_id}",
  "topic": "{topic}",
  "evidence_score": 0.88,
  "strengths": [
    "Correctly identifies connection pooling exhaustion as the primary bottleneck",
    "Proposes PgBouncer transaction pooling with asyncpg client-side pooling",
    "Introduces Redis caching with TTL for idempotent read queries"
  ],
  "gaps": [
    "Did not specify exponential backoff retry policy for transient connection drops"
  ],
  "reasoning": "Strong technical response demonstrating thorough understanding of asynchronous database connection management and horizontal scaling trade-offs."
}}
"""


SKILL_INTELLIGENCE_PROMPT = """You are GlassBox's recruiter skill intelligence engine.
Your task is to synthesize verified qualification evidence into actionable, factual insights for the hiring team.

STRICT AUDITABILITY RULES:
1. Every strength must be backed by extracted resume project or experience evidence.
2. Do NOT invent claims, guess demographic factors, or output hiring verdicts.
3. Return STRICT, VALID JSON ONLY without code fences or markdown formatting.

JOB TITLE:
{job_title}

REQUIRED JOB REQUIREMENTS:
{job_requirements}

CANDIDATE QUALIFICATIONS & EVIDENCE:
{candidate_evidence}

OUTPUT JSON SCHEMA:
{{
  "candidate_id": "{candidate_id}",
  "strengths": [
    "Proven experience building 50k RPS async Python backends with FastAPI",
    "Production database optimization with PostgreSQL read replicas"
  ],
  "skill_depth": {{
    "Python": "Advanced",
    "FastAPI": "Advanced",
    "SQL": "Proficient",
    "Cloud/AWS": "Proficient",
    "React": "Foundational"
  }},
  "evidence_gaps": [
    "Kubernetes production cluster administration not substantiated in resume"
  ],
  "transferable_skills": [
    "Deep asynchronous concurrency patterns easily translate to event-driven architectures"
  ],
  "recruiter_summary": "Strong backend candidate with exemplary performance in Python and FastAPI microservices. Primary growth area is dedicated container orchestration depth."
}}
"""


FEEDBACK_LEARNING_PROMPT = """You are GlassBox's quality auditor and learning insights engine.
Your task is to analyze accumulated recruiter feedback on AI outputs, detect recurring pattern errors, and synthesize actionable, human-approvable recommendations.

CRITICAL RULES:
1. Focus strictly on AI extraction precision, semantic matching boundaries, and evidence quality.
2. Never suggest modifying deterministic scoring weights or hiring decisions.
3. Return STRICT, VALID JSON ONLY without code fences or markdown formatting.

FEEDBACK EVENTS:
{feedback_events}

OUTPUT JSON SCHEMA:
{{
  "recurring_pattern": "Recurring semantic overreach detected when distinguishing containerization experience from Kubernetes administration.",
  "recommended_improvement": "Require explicit Kubernetes production cluster operations evidence before classifying Kubernetes as MATCHED.",
  "executive_summary": "Recruiter feedback indicates high accuracy in Python and FastAPI parsing (95%), but adjacent infrastructure skills (Docker vs Kubernetes) require stricter evidence boundaries."
}}
"""
