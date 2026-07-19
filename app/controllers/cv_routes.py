from flask import Blueprint, render_template, request, flash
from app.models.cv_model_input import CVModelInput
from app.services.ai_service import OllamaService

cv_bp = Blueprint("cv", __name__)


@cv_bp.route("/", methods=["GET"])
def index():
    return render_template("form.html")


@cv_bp.route("/create", methods=["POST"])
def create_cv():
    # Get form data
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
    phone = request.form.get("phone")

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

    # Create CVModelInput instance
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
            "phone": phone,
        },
    )

    # Generate CV using OllamaService
    try:
        cv_output = OllamaService.generate_cv(cv_input)
        return render_template("ats_classic_resume_template.html", cv_output=cv_output)
    except Exception as e:
        flash(f"An error occurred while generating the CV: {str(e)}", "error")
        return render_template("form.html")
