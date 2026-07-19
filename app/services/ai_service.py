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
        "language":"English"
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