import json
import ollama
from app.models.cv_model_input import CVModelInput
from app.models.cv_model_output import CVModelOutput


@staticmethod
def build_prompt(cv: CVModelInput) -> str:
    return f"""
    You are one of the world's best Resume Writers.

    Your job is to write an ATS optimized professional resume.

    IMPORTANT RULES

    - Return ONLY JSON.
    - Never use markdown.
    - Never explain anything.
    - Do not wrap JSON with ```.

    Write the resume for the following target job.

    Target Job

    {cv.target_job_title}

    Target Company

    {cv.target_company}

    Resume Language

    {cv.target_language}

    Resume Style

    {cv.cv_template_style}

    Maximum Pages

    {cv.maximum_page_count}

    ATS Optimized

    {cv.ats_optimized}

    Personal Information

    Name:
    {cv.personal_information.first_name}
    {cv.personal_information.last_name}

    Professional Title

    {cv.personal_information.professional_title}

    Email

    {cv.personal_information.email}

    Phone

    {cv.personal_information.phone_number}

    LinkedIn

    {cv.personal_information.linkedin_url}

    Github

    {cv.personal_information.github_url}

    Portfolio

    {cv.personal_information.portfolio_url}

    Career Summary

    {cv.professional_summary}

    Career Objective

    {cv.career_objective}

    Education

    {cv.educations}

    Work Experience

    {cv.work_experiences}

    Projects

    {cv.projects}

    Technical Skills

    {cv.technical_skills}

    Soft Skills

    {cv.soft_skills}

    Languages

    {cv.languages}

    Certificates

    {cv.certifications}

    Awards

    {cv.awards}

    Volunteer Experience

    {cv.volunteer_experiences}

    Hobbies

    {cv.hobbies}

    Additional Notes

    {cv.additional_prompt}

    Return EXACTLY this JSON schema.

    {{
        "full_name":"",
        "professional_summary":"",
        "career_objective":"",
        "cv_markdown":"",
        "optimized_skills":[],
        "optimized_projects":[],
        "optimized_work_experience":[],
        "optimized_keywords":[],
        "suggested_job_titles":[],
        "improvement_recommendations":[],
        "overall_score":95,
        "language":[]
    }}
    """


@staticmethod
def clean_json(text: str) -> str:

    text = text.strip()

    if text.startswith("```json"):
        text = text.replace("```json", "", 1)

    if text.startswith("```"):
        text = text.replace("```", "", 1)

    if text.endswith("```"):
        text = text[:-3]

    return text.strip()


class OllamaService:
    MODEL_NAME = "qwen2.5:7b"

    @classmethod
    def generate_cv(cls, cv: CVModelInput) -> CVModelOutput:
        prompt = cls.build_prompt(cv)
        try:
            response = ollama.chat(
                model=cls.MODEL_NAME,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an expert ATS Resume Writer, "
                            "HR Recruiter, Career Coach and Technical Recruiter."
                            "Always answer ONLY valid JSON."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                options={"temperature": 0.3, "top_p": 0.9},
            )

            raw = response["message"]["content"]
            raw = cls.clean_json(raw)
            data = json.loads(raw)
            return CVModelOutput(
                full_name=data["full_name"],
                generated_professional_summary=data["professional_summary"],
                generated_career_objective=data["career_objective"],
                generated_cv_markdown=data["cv_markdown"],
                optimized_skills=data["optimized_skills"],
                optimized_projects=data["optimized_projects"],
                optimized_work_experience=data["optimized_work_experience"],
                optimized_keywords=data["optimized_keywords"],
                suggested_job_titles=data["suggested_job_titles"],
                improvement_recommendations=data["improvement_recommendations"],
                overall_score=data["overall_score"],
                language_used=data["language"],
            )

        except json.JSONDecodeError as e:
            raise ValueError(f"Model invalid JSON returned.\n{e}")
        except Exception as e:
            raise RuntimeError(str(e))
