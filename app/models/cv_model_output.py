from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class CVSection:
    title: str
    content: str


@dataclass
class ATSAnalysis:
    ats_score: float
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    missing_keywords: List[str] = field(default_factory=list)
    suggested_keywords: List[str] = field(default_factory=list)
    improvement_suggestions: List[str] = field(default_factory=list)


@dataclass
class CVModelOutput:
    full_name: str
    generated_professional_summary: str
    generated_career_objective: str
    generated_cv_markdown: str
    generated_cv_html: Optional[str] = None
    generated_cover_letter: Optional[str] = None
    optimized_skills: List[str] = field(default_factory=list)
    optimized_projects: List[str] = field(default_factory=list)
    optimized_work_experience: List[str] = field(default_factory=list)
    optimized_keywords: List[str] = field(default_factory=list)
    ats_analysis: Optional[ATSAnalysis] = None
    suggested_job_titles: List[str] = field(default_factory=list)
    improvement_recommendations: List[str] = field(default_factory=list)
    overall_score: float = 0.0
    language_used: Optional[str] = None
    generated_at: Optional[str] = None
