from flask import Blueprint, render_template, request, flash
from app.models.cv_model_input import CVModelInput
from app.services.ai_service import OllamaService

cv_bp = Blueprint("cv", __name__)


@cv_bp.route("/", methods=["GET"])
def index():
    return render_template("form.html")


@cv_bp.route("/create", methods=["POST"])
def create_cv():
    # Zorunlu temel alanlar
    target_job_title = request.form.get("target_job_title")
    target_company = request.form.get("target_company")
    target_language = request.form.get("target_language")
    cv_template_style = request.form.get("cv_template_style")
    maximum_page_count = request.form.get("maximum_page_count")
    ats_optimized = request.form.get("ats_optimized") == "on"

    first_name = request.form.get("first_name")
    last_name = request.form.get("last_name")
    professional_title = request.form.get("professional_title")
    email = request.form.get("email")

    # Validate form data
    if not all(
        [
            target_job_title,
            target_company,
            target_language,
            cv_template_style,
            maximum_page_count,
            first_name,
            last_name,
            professional_title,
            email,
        ]
    ):
        flash("Please fill in all required fields.", "error")
        return render_template("form.html")

    # Create CVModelInput instance (Prompt'taki yapıya birebir uyacak şekilde)
    cv_input = CVModelInput(
        target_job_title=target_job_title,
        target_company=target_company,
        target_language=target_language,
        cv_template_style=cv_template_style,
        maximum_page_count=int(maximum_page_count),
        ats_optimized=ats_optimized,
        personal_information={
            "first_name": first_name,
            "last_name": last_name,
            "professional_title": professional_title,
            "email": email,
            "phone_number": request.form.get(
                "phone_number"
            ),  # Prompt'ta phone_number olarak geçiyordu
            "linkedin_url": request.form.get("linkedin_url"),
            "github_url": request.form.get("github_url"),
            "portfolio_url": request.form.get("portfolio_url"),
        },
        professional_summary=request.form.get("professional_summary"),
        career_objective=request.form.get("career_objective"),
        educations=request.form.get("educations"),
        work_experiences=request.form.get("work_experiences"),
        projects=request.form.get("projects"),
        technical_skills=request.form.get("technical_skills"),
        soft_skills=request.form.get("soft_skills"),
        languages=request.form.get("languages"),
        certifications=request.form.get("certifications"),
        awards=request.form.get("awards"),
        volunteer_experiences=request.form.get("volunteer_experiences"),
        hobbies=request.form.get("hobbies"),
        additional_prompt=request.form.get("additional_prompt"),
    )

    # Generate CV using OllamaService
    try:
        cv_output = OllamaService.generate_cv(cv_input)
        # Hem çıktıyı hem de girdiyi şablona gönderiyoruz (İletişim bilgileri için)
        return render_template(
            "ats_classic_resume_template.html", cv_output=cv_output, cv_input=cv_input
        )
    except ValueError as e:
        flash(f"JSON Parse Error: {str(e)}", "error")
        return render_template("form.html")
    except RuntimeError as e:
        flash(f"Ollama Error: {str(e)}", "error")
        return render_template("form.html")
    except Exception as e:
        flash(f"An unexpected error occurred: {str(e)}", "error")
        return render_template("form.html")
