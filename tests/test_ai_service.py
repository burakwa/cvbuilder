import pytest
from app.models.cv_model_input import CVModelInput
from app.models.cv_model_output import CVModelOutput
from app.services.ai_service import OllamaService
from unittest.mock import patch

def get_valid_mock_response():
    """Ollama'nın başarılı bir şekilde döndürdüğü geçerli JSON yapısı"""
    return {
        "message": {
            "content": """
            {
                "full_name": "John Doe",
                "professional_summary": "Deneyimli bir yazılım mühendisi.",
                "career_objective": "Büyük şirketlerde liderlik yapmak.",
                "cv_markdown": "# John Doe\\nDeneyimler...",
                "optimized_skills": [{"category": "Langs", "skills": ["Python"]}],
                "optimized_projects": [],
                "optimized_work_experience": [],
                "optimized_keywords": ["Python", "FastAPI"],
                "suggested_job_titles": ["Backend Dev"],
                "improvement_recommendations": ["Github ekleyin"],
                "overall_score": 85,
                "language": ["English"]
            }
            """
        }
    }


def get_mock_cv_input():
    """Testler için geçerli bir CVModelInput objesi döndürür.

    Not: Eğer CVModelInput sınıfınız Pydantic ile yazıldıysa ve zorunlu
    alanlar (field required) varsa, buraya o alanları da eksiksiz ekleyin.
    """
    return CVModelInput(
        personal_information={"first_name": "John", "last_name": "Doe"},
        target_job_title="Software Engineer",
        target_company="Tech Corp",
        target_language="English",
        cv_template_style="Modern",
        maximum_page_count=2,
        ats_optimized=True,
    )


class TestCleanJson:
    """Sadece _clean_json metodunu test eder"""

    def test_clean_json_removes_markdown_blocks(self):
        raw = '```json\n{"key": "value"}\n```'
        result = OllamaService._clean_json(raw)
        assert result == '{"key": "value"}'
        assert "```" not in result

    def test_clean_json_fixes_single_quotes(self):
        """Tek tırnak probleminin düzeltilip düzeltilmediğini test eder"""
        raw = "{'project_name': 'Hızlı İnternet Projesi', 'role': 'Yönetici'}"
        result = OllamaService._clean_json(raw)
        assert (
            result == '{"project_name": "Hızlı İnternet Projesi", "role": "Yönetici"}'
        )

    def test_clean_json_fixes_python_booleans_and_none(self):
        """Python mantıksal ifadelerinin JSON formatına çevrildiğini test eder"""
        raw = '{"is_active": True, "is_deleted": False, "middle_name": None}'
        result = OllamaService._clean_json(raw)
        assert result == '{"is_active": true, "is_deleted": false, "middle_name": null}'

    def test_clean_json_handles_clean_input(self):
        """Zaten temiz bir JSON gelirse hiçbir şeyin bozulmadığını test eder"""
        raw = '{"status": "ok"}'
        result = OllamaService._clean_json(raw)
        assert result == '{"status": "ok"}'


class TestGenerateCV:
    """Ana servis metodunun mocker ile test edilmesi"""

    def test_generate_cv_success(self, mocker):
        """Başarılı bir senaryoda CVModelOutput doğru dönüyor mu?"""
        # Dikkat: yolun kendi projenizin yapısına göre doğru olduğundan emin olun
        mock_ollama_chat = mocker.patch("app.services.ai_service.ollama.chat")
        mock_ollama_chat.return_value = get_valid_mock_response()

        result = OllamaService.generate_cv(get_mock_cv_input())

        assert isinstance(result, CVModelOutput)
        assert result.full_name == "John Doe"
        assert result.overall_score == 85
        mock_ollama_chat.assert_called_once()

    def test_generate_cv_handles_single_quotes_in_real_scenario(self, mocker):
        """Model tek tırnak dönerse, _clean_json devreye girip hata vermemeli"""
        mock_ollama_chat = mocker.patch("app.services.ai_service.ollama.chat")

        bad_json_response = {
            "message": {
                "content": "{'full_name': 'Jane Doe', 'overall_score': 90, 'optimized_keywords': ['ATS'], 'optimized_skills': [], 'optimized_projects': [], 'optimized_work_experience': [], 'suggested_job_titles': [], 'improvement_recommendations': [], 'language': [], 'professional_summary': '', 'career_objective': '', 'cv_markdown': ''}"
            }
        }
        mock_ollama_chat.return_value = bad_json_response

        result = OllamaService.generate_cv(get_mock_cv_input())

        assert result.full_name == "Jane Doe"
        assert result.overall_score == 90

    def test_generate_cv_raises_value_error_on_invalid_json(self, mocker):
        """Model tamamen bozuk bir JSON dönerse ValueError fırlatmalı mı?"""
        mock_ollama_chat = mocker.patch("app.services.ai_service.ollama.chat")
        mock_ollama_chat.return_value = {
            "message": {"content": "Bu kesinlikle bir JSON değil ve düzeltilemez."}
        }

        with pytest.raises(ValueError) as exc_info:
            OllamaService.generate_cv(get_mock_cv_input())

        assert "geçersiz bir json" in str(exc_info.value).lower()

    def test_generate_cv_raises_runtime_error_on_connection_fail(self, mocker):
        """Ollama sunucusu kapalıysa veya bağlantı koparsa RuntimeError fırlatmalı mı?"""
        mock_ollama_chat = mocker.patch("app.services.ai_service.ollama.chat")
        mock_ollama_chat.side_effect = Exception("Connection refused")

        with pytest.raises(RuntimeError) as exc_info:
            OllamaService.generate_cv(get_mock_cv_input())

        assert "ollama ile iletişim" in str(exc_info.value).lower()
