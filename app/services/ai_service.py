import json
import ollama
from app.models.cv_model_input import CVModelInput
from app.models.cv_model_output import CVModelOutput


class OllamaService:
    MODEL_NAME = "qwen2.5:7b"

    @classmethod
    def generate_cv(cls, cv: CVModelInput) -> CVModelOutput:
        prompt = cls._build_prompt(cv)
        try:
            response = ollama.chat(
                model=cls.MODEL_NAME,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an expert ATS Resume Writer, "
                            "HR Recruiter, Career Coach and Technical Recruiter. "
                            "Always answer ONLY valid JSON."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                options={"temperature": 0.3, "top_p": 0.9},
            )

            raw = response["message"]["content"]
            raw = cls._clean_json(raw)
            data = json.loads(raw)

            return CVModelOutput(
                full_name=data.get("full_name", ""),
                generated_professional_summary=data.get("professional_summary", ""),
                generated_career_objective=data.get("career_objective", ""),
                generated_cv_markdown=data.get("cv_markdown", ""),
                optimized_skills=data.get("optimized_skills", []),
                optimized_projects=data.get("optimized_projects", []),
                optimized_work_experience=data.get("optimized_work_experience", []),
                optimized_keywords=data.get("optimized_keywords", []),
                suggested_job_titles=data.get("suggested_job_titles", []),
                improvement_recommendations=data.get("improvement_recommendations", []),
                overall_score=int(
                    data.get("overall_score", 0)
                ),  # String dönme ihtimaline karşı int'a çevirdik
                language_used=data.get("language", []),
            )

        except json.JSONDecodeError as e:
            raise ValueError(
                f"Model invalid JSON returned.\nRaw Output:\n{raw}\n\nError: {e}"
            )
        except Exception as e:
            raise RuntimeError(
                f"An error occurred while communicating with Ollama: {str(e)}"
            )

    @staticmethod
    def _build_prompt(cv: CVModelInput) -> str:
        # Dikkat: personal_information bir dict olduğu için .get() ile güvenli erişim yapıyoruz.
        pi = cv.personal_information

        return f"""
        You are one of the world's best Resume Writers.

        Your job is to write an ATS optimized professional resume.

        IMPORTANT RULES

        - Return ONLY JSON.
        - Never use markdown inside the JSON values unless specifically asked.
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
        Name: {pi.get("first_name", "")} {pi.get("last_name", "")}
        Professional Title: {pi.get("professional_title", "")}
        Email: {pi.get("email", "")}
        Phone: {pi.get("phone_number", "")}
        LinkedIn: {pi.get("linkedin_url", "")}
        Github: {pi.get("github_url", "")}
        Portfolio: {pi.get("portfolio_url", "")}

        Career Summary
        {cv.professional_summary or "Not provided"}

        Career Objective
        {cv.career_objective or "Not provided"}

        Education
        {cv.educations or "Not provided"}

        Work Experience
        {cv.work_experiences or "Not provided"}

        Projects
        {cv.projects or "Not provided"}

        Technical Skills
        {cv.technical_skills or "Not provided"}

        Soft Skills
        {cv.soft_skills or "Not provided"}

        Languages
        {cv.languages or "Not provided"}

        Certificates
        {cv.certifications or "Not provided"}

        Awards
        {cv.awards or "Not provided"}

        Volunteer Experience
        {cv.volunteer_experiences or "Not provided"}

        Hobbies
        {cv.hobbies or "Not provided"}

        Additional Notes
        {cv.additional_prompt or "Not provided"}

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
    def _clean_json(text: str) -> str:
        text = text.strip()

        if text.startswith("```json"):
            text = text.replace("```json", "", 1)

        if text.startswith("```"):
            text = text.replace("```", "", 1)

        if text.endswith("```"):
            text = text[:-3]

        return text.strip()
