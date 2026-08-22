"""
GlassBox AI Pydantic Validation Schemas
Strict data contracts for LLM inputs and structured JSON outputs.
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


class SkillSubskills(BaseModel):
    skill: str = Field(..., description="Primary technical skill name")
    subskills: List[str] = Field(default_factory=list, description="Subskills, libraries, or tools related to the skill")


class JDAnalysisRequest(BaseModel):
    job_title: Optional[str] = Field(None, description="Job opening title")
    title: Optional[str] = Field(None, description="Alias for job_title")
    job_description: Optional[str] = Field(None, description="Raw text of the job description")
    jd_text: Optional[str] = Field(None, description="Alias for job_description")

    def get_title(self) -> str:
        return self.job_title or self.title or "Senior Full-Stack Engineer"

    def get_description(self) -> str:
        return self.job_description or self.jd_text or ""


class JDAnalysisResponse(BaseModel):
    status: str = "success"
    job_title: str
    required_skills: List[SkillSubskills] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    minimum_experience: float = 3.0
    competencies: List[str] = Field(default_factory=list)
    responsibilities: List[str] = Field(default_factory=list)
    assessment_topics: List[str] = Field(default_factory=list)
    model_used: str = "gemini-3.6-flash"
    message: Optional[str] = "Job description analyzed and structured requirements extracted."


# ---------------------------------------------------------------------------
# RESUME AI ANALYSIS SCHEMAS
# ---------------------------------------------------------------------------

class ResumeSkillEvidence(BaseModel):
    name: str = Field(..., description="Skill name, e.g. Python")
    subskills: List[str] = Field(default_factory=list, description="Subskills or tools, e.g. ['FastAPI', 'AsyncIO']")
    evidence: str = Field(..., description="Direct quote or factual excerpt from resume")


class ResumeExperienceItem(BaseModel):
    role: str = Field(..., description="Role / title")
    duration_years: float = Field(..., description="Duration in years")
    relevance: str = Field(default="High", description="Relevance to target role")
    evidence: str = Field(..., description="Responsibilities and impact evidence")


class ResumeProjectItem(BaseModel):
    name: str = Field(..., description="Project name")
    description: str = Field(..., description="Project summary")
    skills_demonstrated: List[str] = Field(default_factory=list, description="Skills used")
    evidence: str = Field(..., description="Implementation details and metrics")


class ResumeAnalysisRequest(BaseModel):
    candidate_id: Optional[str] = Field(None, description="Candidate ID in database")
    resume_text: Optional[str] = Field(None, description="Raw or sanitized resume text")
    job_id: Optional[str] = Field("job_001", description="Target job ID")


class ResumeAnalysisResponse(BaseModel):
    status: str = "success"
    candidate_id: str = "C01"
    summary: str = Field(..., description="Concise candidate technical summary")
    skills: List[ResumeSkillEvidence] = Field(default_factory=list)
    experience: List[ResumeExperienceItem] = Field(default_factory=list)
    projects: List[ResumeProjectItem] = Field(default_factory=list)
    missing_requirements: List[str] = Field(default_factory=list)
    unclear_requirements: List[str] = Field(default_factory=list)
    model_used: str = "gemini-3.6-flash"
    message: Optional[str] = "Resume analyzed and structured candidate profile extracted."


# ---------------------------------------------------------------------------
# SEMANTIC EVIDENCE MATCHING SCHEMAS (STEP 3)
# ---------------------------------------------------------------------------

class RequirementMatchDetail(BaseModel):
    requirement: str = Field(..., description="Job requirement name")
    state: str = Field(..., description="MATCHED | PARTIAL | MISSING | UNCLEAR")
    matched: bool = Field(..., description="True if state == 'MATCHED'")
    confidence: float = Field(..., description="Semantic similarity confidence 0.0 - 1.0")
    candidate_evidence: str = Field(default="", description="Factual candidate excerpt from resume")
    matched_subskills: List[str] = Field(default_factory=list, description="Subskills identified in candidate evidence")
    reason: str = Field(..., description="Recruiter-facing explanation of why requirement matched or is missing")


class SemanticMatchBreakdownResponse(BaseModel):
    status: str = "success"
    candidate_id: str
    overall_match_ratio: float = 0.0
    matched_count: int = 0
    partial_count: int = 0
    missing_count: int = 0
    unclear_count: int = 0
    requirements: List[RequirementMatchDetail] = Field(default_factory=list)
    message: Optional[str] = "Semantic evidence matching computed successfully."


# ---------------------------------------------------------------------------
# AI QUESTION GENERATION & EVALUATION SCHEMAS (STEP 4)
# ---------------------------------------------------------------------------

class CandidateQuestion(BaseModel):
    question_id: str = Field(..., description="Unique question identifier, e.g. Q1")
    topic: str = Field(..., description="Technical topic, e.g. FastAPI High-Concurrency")
    scenario: str = Field(..., description="Realistic engineering scenario or dilemma")
    question: str = Field(..., description="Actionable technical question for the candidate")
    rubric: str = Field(..., description="Evaluation criteria for strong answers")
    difficulty: str = Field(default="Senior", description="Junior | Mid | Senior")
    expected_competency: str = Field(..., description="Core competency being evaluated")


class QuestionGenerationRequest(BaseModel):
    job_id: Optional[str] = "job_001"
    job_title: Optional[str] = "Senior Software Engineer"
    required_skills: List[str] = Field(default_factory=list)
    candidate_id: Optional[str] = "C01"
    candidate_skills: Optional[List[str]] = Field(default_factory=list)
    candidate_evidence: Optional[List[str]] = Field(default_factory=list)
    experience_level: Optional[str] = "Senior"


class QuestionGenerationResponse(BaseModel):
    status: str = "success"
    job_id: Optional[str] = "job_001"
    job_title: str
    candidate_id: Optional[str] = None
    candidate_blind_label: Optional[str] = None
    jd_focus: List[str] = Field(default_factory=list)
    candidate_evidence_used: List[str] = Field(default_factory=list)
    questions: List[CandidateQuestion] = Field(default_factory=list)
    model_used: str = "gemini-3.6-flash"
    message: Optional[str] = "Role-specific scenario questions generated successfully."


class AnswerEvaluationRequest(BaseModel):
    question_id: str
    topic: str
    scenario: Optional[str] = ""
    question: str
    rubric: Optional[str] = ""
    candidate_answer: str


class AnswerEvaluationResponse(BaseModel):
    status: str = "success"
    question_id: str
    topic: str
    evidence_score: float = Field(..., description="Numerical score between 0.0 and 1.0")
    strengths: List[str] = Field(default_factory=list, description="Verified engineering strengths in answer")
    gaps: List[str] = Field(default_factory=list, description="Missing technical details or edge cases")
    reasoning: str = Field(..., description="Objective assessment reasoning without hire/reject decision")
    model_used: str = "gemini-3.6-flash"


# ---------------------------------------------------------------------------
# SKILL INTELLIGENCE SCHEMAS (FEATURE 6)
# ---------------------------------------------------------------------------

class SkillIntelligenceRequest(BaseModel):
    candidate_id: str
    job_title: Optional[str] = "Senior Software Engineer"


class SkillIntelligenceResponse(BaseModel):
    status: str = "success"
    candidate_id: str
    strengths: List[str] = Field(default_factory=list, description="Verified candidate core strengths")
    skill_depth: Dict[str, str] = Field(default_factory=dict, description="Skill depth assessments: Advanced | Proficient | Foundational")
    evidence_gaps: List[str] = Field(default_factory=list, description="Unsubstantiated or missing evidence areas")
    transferable_skills: List[str] = Field(default_factory=list, description="Adjacent skills adaptable to target role")
    recruiter_summary: str = Field(..., description="Objective evidence synthesis for recruiter decision-making")
    model_used: str = "gemini-3.6-flash"


# ---------------------------------------------------------------------------
# FEEDBACK LEARNING SCHEMAS (FINAL MAJOR FEATURE)
# ---------------------------------------------------------------------------

class FeedbackSubmissionRequest(BaseModel):
    candidate_id: Optional[str] = None
    job_id: Optional[str] = "job_001"
    ai_feature: str = Field(..., description="JD_ANALYSIS | RESUME_ANALYSIS | SKILL_MATCH | QUESTION_GENERATION | ANSWER_EVALUATION | SKILL_INTELLIGENCE")
    target: str = Field(..., description="Target entity being rated, e.g. FastAPI, Kubernetes, Summary")
    feedback_type: str = Field(..., description="CORRECT | INCORRECT | PARTIALLY_CORRECT | MISSING | IRRELEVANT")
    rating: Optional[int] = 5
    comment: Optional[str] = ""
    corrected_value: Optional[str] = ""


class FeedbackItemResponse(BaseModel):
    id: int
    candidate_id: Optional[str] = None
    job_id: str = "job_001"
    ai_feature: str
    target: str
    feedback_type: str
    rating: int = 5
    comment: str = ""
    corrected_value: str = ""
    created_at: str
    status: str = "LOGGED"
    bias_flag_reason: str = ""


class RecurringIssueItem(BaseModel):
    feature: str
    issue: str
    frequency: int
    target: Optional[str] = ""
    evidence_examples: List[str] = Field(default_factory=list)


class LearningAnalysisResponse(BaseModel):
    total_feedback: int
    accuracy_by_feature: Dict[str, float]
    recurring_issues: List[RecurringIssueItem] = Field(default_factory=list)
    recommended_improvements: List[str] = Field(default_factory=list)
    quarantined_proxy_biases: List[Dict[str, Any]] = Field(default_factory=list)
    gemini_summary: Optional[str] = None
