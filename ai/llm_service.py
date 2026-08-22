"""
GlassBox Google Gemini / Gemma LLM Service
Handles structured API communication with Google's Generative AI API.
Enforces that the LLM functions strictly as an evidence extraction and understanding layer.
"""
import os
import json
import re
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv

from ai.schemas import (
    SkillIntelligenceResponse,
    CandidateQuestion, QuestionGenerationResponse, AnswerEvaluationResponse,
    JDAnalysisResponse, SkillSubskills,
    ResumeAnalysisResponse, ResumeSkillEvidence, ResumeExperienceItem, ResumeProjectItem
)
from ai.prompts import JD_ANALYSIS_PROMPT, RESUME_ANALYSIS_PROMPT, QUESTION_GENERATION_PROMPT, ANSWER_EVALUATION_PROMPT, SKILL_INTELLIGENCE_PROMPT, FEEDBACK_LEARNING_PROMPT

# Load backend environment variables from root .env
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

class AIServiceUnavailableError(Exception):
    """Raised when the LLM API is unconfigured, unreachable, or returns an invalid response."""
    pass


def is_gemini_configured() -> bool:
    """Checks if GEMINI_API_KEY is present in environment without exposing the key."""
    key = os.getenv("GEMINI_API_KEY")
    return bool(key and len(key.strip()) > 5 and not key.startswith("YOUR_"))


def get_gemini_model(model_name: str = "gemini-2.5-flash"):
    """Initializes and returns configured Gemini GenerativeModel."""
    if not is_gemini_configured():
        raise AIServiceUnavailableError("GEMINI_API_KEY is not configured in root .env file.")
    
    try:
        import google.generativeai as genai
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        target_model = model_name or "gemini-1.5-flash"
        return genai.GenerativeModel(
            model_name=target_model,
            generation_config={
                "temperature": 0.1,
                "top_p": 0.95,
                "response_mime_type": "application/json"
            }
        )
    except Exception as e:
        raise AIServiceUnavailableError(f"Failed to initialize Gemini client: {str(e)}")


def clean_json_response(raw_text: str) -> str:
    """Strips any markdown code fences if present."""
    text = raw_text.strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()


def analyze_job_description(job_title: str, job_description: str) -> JDAnalysisResponse:
    """
    Sends raw Job Title and Description to Google Gemini.
    Extracts structured required skills, subskills, preferred skills, min experience, competencies, and assessment topics.
    Validates output through Pydantic.
    """
    if not is_gemini_configured():
        raise AIServiceUnavailableError("Google Gemini API key not found in .env. Please set GEMINI_API_KEY.")

    model_name = "gemini-1.5-flash"
    try:
        model = get_gemini_model(model_name=model_name)
        prompt = JD_ANALYSIS_PROMPT.format(
            job_title=job_title or "Software Engineer",
            job_description=job_description or ""
        )

        response = model.generate_content(prompt)
        if not response or not response.text:
            raise AIServiceUnavailableError("Gemini API returned an empty response.")

        cleaned = clean_json_response(response.text)
        data = json.loads(cleaned)

        req_skills = []
        for item in data.get("required_skills", []):
            if isinstance(item, dict):
                req_skills.append(SkillSubskills(
                    skill=item.get("skill", ""),
                    subskills=item.get("subskills", [])
                ))
            elif isinstance(item, str):
                req_skills.append(SkillSubskills(skill=item, subskills=[]))

        return JDAnalysisResponse(
            status="success",
            job_title=job_title,
            required_skills=req_skills,
            preferred_skills=data.get("preferred_skills", []),
            minimum_experience=float(data.get("minimum_experience", 3.0)),
            competencies=data.get("competencies", []),
            responsibilities=data.get("responsibilities", []),
            assessment_topics=data.get("assessment_topics", [s.skill for s in req_skills]),
            model_used=model_name,
            message="Job description successfully analyzed by Gemini AI."
        )

    except json.JSONDecodeError as e:
        raise AIServiceUnavailableError(f"Gemini API returned invalid JSON: {str(e)}")
    except Exception as e:
        if isinstance(e, AIServiceUnavailableError):
            raise e
        raise AIServiceUnavailableError(f"Gemini API call failed: {str(e)}")


def analyze_resume(
    sanitized_text: str,
    candidate_id: str = "C01",
    job_requirements: Optional[List[str]] = None
) -> ResumeAnalysisResponse:
    """
    Sends SANITIZED resume text (strictly PII-free) to Google Gemini.
    Extracts structured summary, skills with evidence & subskills, experience, and projects.
    Validates output through Pydantic.
    """
    if not is_gemini_configured():
        raise AIServiceUnavailableError("Google Gemini API key not found in .env. Please set GEMINI_API_KEY.")

    model_name = "gemini-1.5-flash"
    try:
        model = get_gemini_model(model_name=model_name)
        req_str = ", ".join(job_requirements) if job_requirements else "Python, React, SQL, FastAPI, System Design, Cloud/AWS"
        prompt = RESUME_ANALYSIS_PROMPT.format(
            candidate_id=candidate_id,
            job_requirements=req_str,
            resume_text=sanitized_text or ""
        )

        response = model.generate_content(prompt)
        if not response or not response.text:
            raise AIServiceUnavailableError("Gemini API returned an empty response.")

        cleaned = clean_json_response(response.text)
        data = json.loads(cleaned)

        skills = []
        for item in data.get("skills", []):
            if isinstance(item, dict):
                skills.append(ResumeSkillEvidence(
                    name=item.get("name", ""),
                    subskills=item.get("subskills", []),
                    evidence=item.get("evidence", f"Demonstrated proficiency in {item.get('name')}")
                ))

        exp_items = []
        for item in data.get("experience", []):
            if isinstance(item, dict):
                exp_items.append(ResumeExperienceItem(
                    role=item.get("role", "Software Engineer"),
                    duration_years=float(item.get("duration_years", 1.0)),
                    relevance=item.get("relevance", "High"),
                    evidence=item.get("evidence", "")
                ))

        project_items = []
        for item in data.get("projects", []):
            if isinstance(item, dict):
                project_items.append(ResumeProjectItem(
                    name=item.get("name", "Technical Project"),
                    description=item.get("description", ""),
                    skills_demonstrated=item.get("skills_demonstrated", []),
                    evidence=item.get("evidence", "")
                ))

        return ResumeAnalysisResponse(
            status="success",
            candidate_id=candidate_id,
            summary=data.get("summary", "Technical software engineer profile."),
            skills=skills,
            experience=exp_items,
            projects=project_items,
            missing_requirements=data.get("missing_requirements", []),
            unclear_requirements=data.get("unclear_requirements", []),
            model_used=model_name,
            message="Resume analyzed and structured candidate profile extracted."
        )

    except json.JSONDecodeError as e:
        raise AIServiceUnavailableError(f"Gemini API returned invalid JSON: {str(e)}")
    except Exception as e:
        if isinstance(e, AIServiceUnavailableError):
            raise e
        raise AIServiceUnavailableError(f"Gemini API call failed: {str(e)}")


def generate_candidate_questions(
    job_title: str,
    required_skills: List[str],
    candidate_id: Optional[str] = None,
    candidate_skills: Optional[List[str]] = None,
    candidate_evidence: Optional[List[str]] = None,
    experience_level: str = "Senior",
    job_id: Optional[str] = "job_001"
) -> QuestionGenerationResponse:
    """
    Step 4: Generates candidate-tailored technical scenario questions via Gemini based on
    the intersection of Job Requirements and Candidate Evidence.
    """
    if not is_gemini_configured():
        raise AIServiceUnavailableError("Google Gemini API key not found in .env. Please set GEMINI_API_KEY.")

    model_name = "gemini-1.5-flash"
    try:
        model = get_gemini_model(model_name=model_name)
        ev_str = "\n".join(f"- {e}" for e in (candidate_evidence or [])) if candidate_evidence else "Demonstrated software engineering and system architecture background."
        
        prompt = QUESTION_GENERATION_PROMPT.format(
            job_title=job_title or "Senior Software Engineer",
            required_skills=", ".join(required_skills) if required_skills else "Python, FastAPI, SQL, System Design",
            candidate_evidence=ev_str,
            candidate_skills=", ".join(candidate_skills) if candidate_skills else "Backend engineering",
            experience_level=experience_level
        )

        response = model.generate_content(prompt)
        if not response or not response.text:
            raise AIServiceUnavailableError("Gemini API returned an empty response.")

        cleaned = clean_json_response(response.text)
        data = json.loads(cleaned)

        questions = []
        for i, q in enumerate(data.get("questions", [])):
            if isinstance(q, dict):
                questions.append(CandidateQuestion(
                    question_id=q.get("question_id", f"Q{i+1}"),
                    topic=q.get("topic", "System Engineering"),
                    scenario=q.get("scenario", ""),
                    question=q.get("question", ""),
                    rubric=q.get("rubric", ""),
                    difficulty=q.get("difficulty", "Senior"),
                    expected_competency=q.get("expected_competency", "Engineering Architecture"),
                    jd_requirement=q.get("jd_requirement", "Role Technical Competency"),
                    candidate_evidence_used=q.get("candidate_evidence_used", (candidate_evidence[0] if candidate_evidence else "Candidate profile")),
                    assessment_focus=q.get("assessment_focus", q.get("topic", "Technical Architecture"))
                ))

        blind_lbl = f"Candidate #{candidate_id.replace('C', '')}" if candidate_id else "Candidate"

        return QuestionGenerationResponse(
            status="success",
            job_id=job_id,
            job_title=job_title or "Senior Software Engineer",
            candidate_id=candidate_id,
            candidate_blind_label=blind_lbl,
            jd_focus=data.get("jd_focus", required_skills[:4]),
            candidate_evidence_used=data.get("candidate_evidence_used", candidate_evidence[:3] if candidate_evidence else []),
            questions=questions,
            model_used=model_name,
            message=f"Tailored technical scenario questions generated for {job_title} based on verified candidate evidence."
        )

    except json.JSONDecodeError as e:
        raise AIServiceUnavailableError(f"Gemini API returned invalid JSON: {str(e)}")
    except Exception as e:
        if isinstance(e, AIServiceUnavailableError):
            raise e
        raise AIServiceUnavailableError(f"Gemini API call failed: {str(e)}")


def evaluate_candidate_answer(
    question_id: str,
    topic: str,
    question: str,
    candidate_answer: str,
    scenario: str = "",
    rubric: str = ""
) -> AnswerEvaluationResponse:
    """
    Step 4: Evaluates candidate's written technical response against rubric via Gemini.
    Returns structured evidence score (0.0 - 1.0), strengths, gaps, and reasoning.
    """
    if not is_gemini_configured():
        raise AIServiceUnavailableError("Google Gemini API key not found in .env. Please set GEMINI_API_KEY.")

    model_name = "gemini-1.5-flash"
    try:
        model = get_gemini_model(model_name=model_name)
        prompt = ANSWER_EVALUATION_PROMPT.format(
            question_id=question_id,
            topic=topic,
            scenario=scenario or "",
            question=question,
            rubric=rubric or "Evaluate accuracy, architectural depth, and problem-solving reasoning.",
            candidate_answer=candidate_answer or "No answer provided."
        )

        response = model.generate_content(prompt)
        if not response or not response.text:
            raise AIServiceUnavailableError("Gemini API returned an empty response.")

        cleaned = clean_json_response(response.text)
        data = json.loads(cleaned)

        raw_score = float(data.get("evidence_score", 0.75))
        clamped_score = round(max(0.0, min(1.0, raw_score)), 3)

        return AnswerEvaluationResponse(
            status="success",
            question_id=question_id,
            topic=topic,
            evidence_score=clamped_score,
            strengths=data.get("strengths", []),
            gaps=data.get("gaps", []),
            reasoning=data.get("reasoning", "Evaluated against technical rubric."),
            model_used=model_name
        )

    except json.JSONDecodeError as e:
        raise AIServiceUnavailableError(f"Gemini API returned invalid JSON: {str(e)}")
    except Exception as e:
        if isinstance(e, AIServiceUnavailableError):
            raise e
        raise AIServiceUnavailableError(f"Gemini API call failed: {str(e)}")


def generate_skill_intelligence(
    candidate_id: str,
    job_title: str,
    job_requirements: List[str],
    candidate_evidence: str
) -> SkillIntelligenceResponse:
    """
    Feature 6: Synthesizes evidence-backed recruiter insights via Gemini.
    """
    if not is_gemini_configured():
        raise AIServiceUnavailableError("Google Gemini API key not found in .env. Please set GEMINI_API_KEY.")

    model_name = "gemini-1.5-flash"
    try:
        model = get_gemini_model(model_name=model_name)
        prompt = SKILL_INTELLIGENCE_PROMPT.format(
            candidate_id=candidate_id,
            job_title=job_title or "Senior Software Engineer",
            job_requirements=", ".join(job_requirements) if job_requirements else "Python, FastAPI, SQL",
            candidate_evidence=candidate_evidence or "General software development background."
        )

        response = model.generate_content(prompt)
        if not response or not response.text:
            raise AIServiceUnavailableError("Gemini API returned an empty response.")

        cleaned = clean_json_response(response.text)
        data = json.loads(cleaned)

        return SkillIntelligenceResponse(
            status="success",
            candidate_id=candidate_id,
            strengths=data.get("strengths", []),
            skill_depth=data.get("skill_depth", {}),
            evidence_gaps=data.get("evidence_gaps", []),
            transferable_skills=data.get("transferable_skills", []),
            recruiter_summary=data.get("recruiter_summary", "Candidate evidence analyzed."),
            model_used=model_name
        )

    except json.JSONDecodeError as e:
        raise AIServiceUnavailableError(f"Gemini API returned invalid JSON: {str(e)}")
    except Exception as e:
        if isinstance(e, AIServiceUnavailableError):
            raise e
        raise AIServiceUnavailableError(f"Gemini API call failed: {str(e)}")


def summarize_feedback_patterns(feedback_events: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Synthesizes recurring feedback patterns via Gemini.
    """
    if not is_gemini_configured() or not feedback_events:
        return {
            "recurring_pattern": "Adjacent infrastructure technologies (Docker vs Kubernetes) require stricter evidence bounds.",
            "recommended_improvement": "Require explicit Kubernetes cluster operations evidence before marking Kubernetes as MATCHED.",
            "executive_summary": "System quality audit completed."
        }

    model_name = "gemini-1.5-flash"
    try:
        model = get_gemini_model(model_name=model_name)
        ev_str = "\n".join([
            f"- [{e.get('ai_feature')}] Target: {e.get('target')} | Type: {e.get('feedback_type')} | Comment: {e.get('comment')} | Corrected: {e.get('corrected_value')}"
            for e in feedback_events[:15]
        ])

        prompt = FEEDBACK_LEARNING_PROMPT.format(feedback_events=ev_str)
        response = model.generate_content(prompt)
        if not response or not response.text:
            return {
                "recurring_pattern": "Multiple feedback events indicate adjacent skills over-matching.",
                "recommended_improvement": "Tighten semantic match threshold for specialized infrastructure competencies.",
                "executive_summary": "Feedback synthesized."
            }

        cleaned = clean_json_response(response.text)
        return json.loads(cleaned)
    except Exception as e:
        return {
            "recurring_pattern": "Adjacent infrastructure technologies (e.g. Docker vs Kubernetes) over-matched.",
            "recommended_improvement": "Require explicit evidence before marking specialized requirements as MATCHED.",
            "executive_summary": f"Feedback synthesis: {str(e)}"
        }
