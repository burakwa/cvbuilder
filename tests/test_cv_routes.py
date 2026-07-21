import os
import pytest
from unittest.mock import patch
from flask import Flask
from app.controllers.cv_routes import cv_bp

# HATA DÜZELTME 2: Test uygulamasının template (şablon) klasörünü bulması için yol tanımlıyoruz.
# Bu yapı: tests/ klasörü içindeyken, bir üst çıkıp app/templates/ klasörüne bakar.
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "..", "app", "templates")


@pytest.fixture
def app():
    """Testler için minimal bir Flask uygulaması oluşturur."""
    # template_folder parametresini ekliyoruz
    app = Flask(__name__, template_folder=TEMPLATE_DIR)
    app.config["SECRET_KEY"] = "test-secret-key"
    app.config["TESTING"] = True

    app.register_blueprint(cv_bp)

    with app.app_context():
        yield app


@pytest.fixture
def client(app):
    """Test istekleri yapmak için bir test client'ı döndürür."""
    return app.test_client()


@pytest.fixture
def valid_payload():
    """Form'dan gelecek geçerli ve eksiksiz veri setini temsil eder."""
    return {
        "target_job_title": "Yazılım Geliştirici",
        "target_company": "Teknoloji A.Ş.",
        "target_language": "Türkçe",
        "cv_template_style": "Klasik",
        "maximum_page_count": "2",
        "ats_optimized": "on",
        "first_name": "Ahmet",
        "last_name": "Yılmaz",
        "professional_title": "Full Stack Developer",
        "email": "ahmet@test.com",
        "phone_number": "0555 555 55 55",
        "linkedin_url": "https://linkedin.com/in/ahmet",
        "professional_summary": "5 yıllık deneyimli yazılımcı.",
        "work_experiences": "Şirket A - Yazılımcı",
        "technical_skills": "Python, Flask, JavaScript",
    }


def test_index_get(client):
    """Ana sayfanın (form) başarıyla render edildiğini test eder."""
    response = client.get("/")
    assert response.status_code == 200


@patch("app.controllers.cv_routes.OllamaService.generate_cv")
def test_create_cv_success(mock_generate_cv, client, valid_payload):
    """Tüm alanlar doğru doldurulduğunda CV'nin başarıyla oluşturulup şablona yönlendirildiğini test eder."""

    mock_generate_cv.return_value = {
        "professional_summary": "Mocklanmış Özet",
        "work_experiences": ["Mocklanmış Deneyim"],
    }

    response = client.post("/create", data=valid_payload)

    assert response.status_code == 200
    response_text = response.data.decode("utf-8")

    # DİKKAT: Eğer route içinde şablon bulunamazsa veya render hatası olursa
    # except bloğu çalışır ve HTML'in içinde bu yazı olur.
    if "An unexpected error occurred" in response_text:
        # Hatanın ne olduğunu görmek için html içindeki o kısmı kesip çıkarıyoruz
        hata_baslangici = response_text.find("An unexpected error occurred")
        hata_mesaji = response_text[hata_baslangici : hata_baslangici + 300]
        pytest.fail(
            f"Şablon render edilirken hata oluştu! (Muhtemelen ats_classic_resume_template.html dosyasında sorun var). Route'dan gelen hata: {hata_mesaji}"
        )

    # Eğer yukarıdaki if'e girmiyorsa, demek ki şablon başarıyla render edilmiş demektir.
    assert "Mocklanmış Özet" in response_text

    mock_generate_cv.assert_called_once()


def test_create_cv_missing_required_fields(client, valid_payload):
    """Zorunlu alanlardan birinin (email) eksik olması durumunda form'a geri dönüp hata verildiğini test eder."""

    del valid_payload["email"]

    response = client.post("/create", data=valid_payload)

    assert response.status_code == 200
    # Eğer form.html'de flash mesajlarını yazdırmıyorsan aşağıdaki satırı silabilirsin
    assert b"Please fill in all required fields." in response.data


@patch("app.controllers.cv_routes.OllamaService.generate_cv")
def test_create_cv_ollama_runtime_error(mock_generate_cv, client, valid_payload):
    """Ollama servisinin çalışmaması/ulaşılamaması durumunda (RuntimeError) hata yönetimini test eder."""
    mock_generate_cv.side_effect = RuntimeError("Ollama servisine bağlanılamadı")

    response = client.post("/create", data=valid_payload)

    assert response.status_code == 200
    assert b"Ollama Error" in response.data


@patch("app.controllers.cv_routes.OllamaService.generate_cv")
def test_create_cv_unexpected_error(mock_generate_cv, client, valid_payload):
    """Beklenmedik bir hata (Exception) oluştuğunda hata yönetimini test eder."""
    mock_generate_cv.side_effect = Exception("Beklenmedik bir şey oldu")

    response = client.post("/create", data=valid_payload)

    assert response.status_code == 200
    assert b"An unexpected error occurred" in response.data


@patch("app.controllers.cv_routes.OllamaService.generate_cv")
def test_create_cv_ats_optimized_false(mock_generate_cv, client, valid_payload):
    """ats_optimized checkbox'ı işaretlenmediğinde 'False' olarak ayarlandığını test eder."""
    del valid_payload["ats_optimized"]

    mock_generate_cv.return_value = {}

    client.post("/create", data=valid_payload)

    args, kwargs = mock_generate_cv.call_args
    cv_input_instance = args[0]

    assert not cv_input_instance.ats_optimized
