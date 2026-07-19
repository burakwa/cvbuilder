from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class PersonalInformation:
    first_name: str
    last_name: str
    professional_title: str
    email: str
    phone_number: str
    country: str
    city: str
    address: Optional[str] = None
    postal_code: Optional[str] = None
    nationality: Optional[str] = None
    date_of_birth: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    website_url: Optional[str] = None


@dataclass
class Education:
    institution_name: str
    degree: str
    field_of_study: str
    start_date: str
    end_date: Optional[str]
    gpa: Optional[str] = None
    description: Optional[str] = None


@dataclass
class WorkExperience:
    company_name: str
    job_title: str
    employment_type: Optional[str]
    location: Optional[str]
    start_date: str
    end_date: Optional[str]
    currently_working: bool = False
    responsibilities: List[str] = field(default_factory=list)
    achievements: List[str] = field(default_factory=list)
    technologies_used: List[str] = field(default_factory=list)


@dataclass
class Project:
    project_name: str
    role: Optional[str]
    description: str
    technologies: List[str]
    github_url: Optional[str] = None
    live_demo_url: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    achievements: List[str] = field(default_factory=list)


@dataclass
class Skill:
    skill_name: str
    proficiency_level: Optional[str] = None
    years_of_experience: Optional[float] = None


@dataclass
class Language:
    language_name: str
    proficiency_level: str


@dataclass
class Certificate:
    certificate_name: str
    issuing_organization: str
    issue_date: Optional[str]
    expiration_date: Optional[str] = None
    credential_id: Optional[str] = None
    credential_url: Optional[str] = None


@dataclass
class Award:
    award_name: str
    organization: str
    award_date: Optional[str]
    description: Optional[str] = None


@dataclass
class Publication:
    title: str
    publisher: str
    publication_date: Optional[str]
    url: Optional[str] = None
    description: Optional[str] = None


@dataclass
class VolunteerExperience:
    organization: str
    role: str
    start_date: str
    end_date: Optional[str]
    description: Optional[str] = None


@dataclass
class Reference:
    full_name: str
    company: Optional[str]
    position: Optional[str]
    email: Optional[str]
    phone_number: Optional[str]


@dataclass
class CVModelInput:
    personal_information: PersonalInformation
    professional_summary: Optional[str] = None
    career_objective: Optional[str] = None
    educations: List[Education] = field(default_factory=list)
    work_experiences: List[WorkExperience] = field(default_factory=list)
    projects: List[Project] = field(default_factory=list)
    technical_skills: List[Skill] = field(default_factory=list)
    soft_skills: List[str] = field(default_factory=list)
    languages: List[Language] = field(default_factory=list)
    certifications: List[Certificate] = field(default_factory=list)
    awards: List[Award] = field(default_factory=list)
    publications: List[Publication] = field(default_factory=list)
    volunteer_experiences: List[VolunteerExperience] = field(default_factory=list)
    hobbies: List[str] = field(default_factory=list)
    references: List[Reference] = field(default_factory=list)
    additional_information: Optional[str] = None

    # AI Instructions
    target_job_title: Optional[str] = None
    target_company: Optional[str] = None
    target_country: Optional[str] = None
    target_language: str = "English"
    cv_template_style: str = "Modern"
    cv_tone: str = "Professional"
    maximum_page_count: int = 1
    ats_optimized: bool = True
    include_photo: bool = False
    include_references: bool = False
    highlight_projects: bool = True
    highlight_achievements: bool = True
    optimize_keywords: bool = True
    additional_prompt: Optional[str] = None
