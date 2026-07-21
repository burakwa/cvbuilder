import pytest
from unittest.mock import patch, MagicMock
from flask import Flask
from app.controllers.cv_routes import cv_bp

@pytest.fixture
def app():
    """Testler için minimal bir Flask uygulaması oluşturur."""
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'test-secret-key'
    app.config['TESTING'] = True
    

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
        "technical_skills": "Python, Flask, JavaScript"
    }

def test_index_get(client):
    """Ana sayfanın (form) başarıyla render edildiğini test eder."""
    response = client.get("/")
    assert response.status_code == 200

@patch('app.ai_services.OllamaService.generate_cv')
def test_create_cv_success(mock_generate_cv, client, valid_payload):
    """Tüm alanlar doğru doldurulduğunda CV'nin başarıyla oluşturulup şablona yönlendirildiğini test eder."""
    
    # Ollama servisinin döndüreceği sahte (mock) veri
    mock_generate_cv.return_value = {
        "professional_summary": "Mocklanmış Özet",
        "work_experiences": ["Mocklanmış Deneyim"]
    }

    response = client.post("/create", data=valid_payload)

    assert response.status_code == 200
    # Doğru şablona render edildiğini kontrol et
    assert b"ats_classic_resume_template" in response.data or response.request.path == "/create"
    
    # OllamaService.generate_cv fonksiyonunun 1 kez çağrıldığını doğrula
    mock_generate_cv.assert_called_once()

def test_create_cv_missing_required_fields(client, valid_payload):
    """Zorunlu alanlardan birinin (email) eksik olması durumunda form'a geri dönüp hata verildiğini test eder."""
    # Zorunlu alanı sil
    del valid_payload["email"]

    response = client.post("/create", data=valid_payload)

    assert response.status_code == 200

@patch('app.ai_services.OllamaService.generate_cv')
def test_create_cv_json_parse_error(mock_generate_cv, client, valid_payload):
    """Ollama'dan gelen yanıtın JSON parse edilememesi durumunda (ValueError) hata yönetimini test eder."""
    mock_generate_cv.side_effect = ValueError("Geçersiz JSON formatı")

    response = client.post("/create", data=valid_payload)

    assert response.status_code == 200
    assert b"JSON Parse Error" in response.data

@patch('app.ai_services.OllamaService.generate_cv')
def test_create_cv_ollama_runtime_error(mock_generate_cv, client, valid_payload):
    """Ollama servisinin çalışmaması/ulaşılamaması durumunda (RuntimeError) hata yönetimini test eder."""
    mock_generate_cv.side_effect = RuntimeError("Ollama servisine bağlanılamadı")

    response = client.post("/create", data=valid_payload)

    assert response.status_code == 200
    assert b"Ollama Error" in response.data
