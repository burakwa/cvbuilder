import json
import re  # <-- 1. EKLENDİ: Tek tırnak düzeltme işlemi için gereklidir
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
                            "Sen dünyanın en iyi CV Yazarı, Kariyer Koçu, ATS (Applicant Tracking System) Uzmanı ve İnsan Kaynakları Yöneticisisin. "
                            "Görevin, verilen ham bilgileri alıp, hedef pozisyona tam uyumlu, profesyonel, detaylı ve etkileyici bir CV'ye dönüştürmek.\n"
                            "KURALLAR:\n"
                            "1. CEVABINI KESİNLİKLE SADECE GEÇERLİ BİR JSON OLARAK VER.\n"
                            "2. JSON dışında hiçbir açıklama, selamlaşma veya markdown kod bloğu (```) kullanma.\n"
                            "3. Cümleleri KISMA. Detaylı, açıklamalı ve zengin bir dil kullan. Özetler en az 4-5 cümle olmalıdır.\n"
                            "4. İş deneyimlerinde STAR (Situation, Task, Action, Result) metodunu kullan ve güçlü eylem fiilleri (Geliştirdim, Yönettim, Artırdım vb.) kullan.\n"
                            "5. Hedeflenen dili ve üslubu harfiyen uygula."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                # KRİTİK DÜZENLEMELER BURADA:
                format="json",  # <-- 2. EKLENDİ: Ollama'nın token üretimini JSON grammara kilitleyerek tek tırnak problemini kökten çözer
                options={
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "num_predict": 4096,
                },
            )

            raw = response["message"]["content"]
            raw = cls._clean_json(
                raw
            )  # Artık hem markdown'ı temizler hem de tek tırnağı çift tırnağa çevirir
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
                overall_score=int(data.get("overall_score", 0)),
                language_used=data.get("language", []),
            )

        except json.JSONDecodeError as e:
            raise ValueError(
                f"Model geçersiz bir JSON döndürdü.\nHam Çıktı:\n{raw}\n\nHata: {e}"
            )
        except Exception as e:
            raise RuntimeError(
                f"Ollama ile iletişim sırasında bir hata oluştu: {str(e)}"
            )

    @staticmethod
    def _build_prompt(cv: CVModelInput) -> str:
        pi = cv.personal_information

        return f"""
        Aşağıdaki ham bilgileri kullanarak "{cv.target_job_title}" pozisyonu için "{cv.target_company}" şirketine özel, "{cv.target_language}" dilinde, "{cv.cv_template_style}" tarzında, maksimum {cv.maximum_page_count} sayfalık bir CV oluştur. ATS uyumlu: {cv.ats_optimized}.

        KİŞİSEL BİLGİLER
        Ad Soyad: {pi.get("first_name", "")} {pi.get("last_name", "")}
        Unvan: {pi.get("professional_title", "")}
        İletişim: {pi.get("email", "")} | {pi.get("phone_number", "")}
        Linkler: LinkedIn: {pi.get("linkedin_url", "")} | Github: {pi.get("github_url", "")} | Portfolio: {pi.get("portfolio_url", "")}

        MEVCUT BİLGİLER
        - Kariyer Özeti: {cv.professional_summary or "Belirtilmemiş"}
        - Kariyer Hedefi: {cv.career_objective or "Belirtilmemiş"}
        - Eğitim: {cv.educations or "Belirtilmemiş"}
        - İş Deneyimi: {cv.work_experiences or "Belirtilmemiş"}
        - Projeler: {cv.projects or "Belirtilmemiş"}
        - Teknik Yetenekler: {cv.technical_skills or "Belirtilmemiş"}
        - Sosyal Yetenekler: {cv.soft_skills or "Belirtilmemiş"}
        - Diller: {cv.languages or "Belirtilmemiş"}
        - Sertifikalar: {cv.certifications or "Belirtilmemiş"}
        - Ödüller: {cv.awards or "Belirtilmemiş"}
        - Gönüllü Çalışmalar: {cv.volunteer_experiences or "Belirtilmemiş"}
        - Hobiler: {cv.hobbies or "Belirtilmemiş"}
        - Ek Notlar: {cv.additional_prompt or "Yok"}

        Lütfen aşağıdaki JSON şemasını TAMAMEN DOLDURARAK döndür. İç içe dizilerin (array) yapısına dikkat et. Metinleri uzat ve zenginleştir.

        {{
            "full_name": "{pi.get("first_name", "")} {pi.get("last_name", "")}",
            "professional_summary": "En az 4-5 cümlelik, etkileyici ve hedef pozisyona odaklı detaylı bir profesyonel özet yaz.",
            "career_objective": "Kariyer hedefini detaylı ve vizyoner bir şekilde ifade et.",
            "cv_markdown": "Tüm CV'yi baştan sona, detaylı, uzun ve profesyonel bir Markdown formatında yaz. Kısaltmalar yapma, her deneyimi ve projeyi madde madde uzun uzun anlat.",
            "optimized_skills": [
                {{
                    "category": "Programlama Dilleri",
                    "skills": ["Python", "JavaScript"]
                }}
            ],
            "optimized_projects": [
                {{
                    "project_name": "Proje Adı",
                    "role": "Rolünüz",
                    "technologies": ["Tech1", "Tech2"],
                    "description": "Projeyi detaylıca anlatan uzun bir paragraf ve maddeler yaz."
                }}
            ],
            "optimized_work_experience": [
                {{
                    "company_name": "Şirket Adı",
                    "job_title": "Görev Unvanı",
                    "duration": "Başlangıç - Bitiş",
                    "location": "Şehir, Ülke",
                    "bullets": [
                        "Güçlü bir eylem fiili ile başlayan, ne yaptığını, nasıl yaptığını ve sonucunu belirten detaylı cümle.",
                        "Bir başka başarının detaylı açıklaması."
                    ]
                }}
            ],
            "optimized_keywords": ["ATS için anahtar kelime 1", "anahtar kelime 2"],
            "suggested_job_titles": ["Önerilen İş Unvanı 1", "Önerilen İş Unvanı 2"],
            "improvement_recommendations": ["CV'nin daha iyi olması için detaylı öneri 1", "öneri 2"],
            "overall_score": 85,
            "language": ["{cv.target_language}"]
        }}
        """

    @staticmethod
    def _clean_json(text: str) -> str:
        # 1. Adım: Markdown blokları temizle
        text = text.strip()
        if text.startswith("```json"):
            text = text.replace("```json", "", 1)
        if text.startswith("```"):
            text = text.replace("```", "", 1)
        if text.endswith("```"):
            text = text[:-3]

        # <-- 3. EKLENDİ: GÜVENLİK AĞI (Fallback) -->
        # Eğer Ollama format="json" desteklemiyorsa veya hata yaparsa,
        # Python sözlük formatındaki tek tırnakları ('') JSON çift tırnaklarına ("") çevirir.

        # Python mantıksal ifadelerini JSON formatına çevir
        text = (
            text.replace(": True", ": true")
            .replace(": False", ": false")
            .replace(": None", ": null")
        )

        # Kaçış karakteri (\) olmayan tek tırnakları çift tırnağa çevir
        text = re.sub(r"(?<!\\)'", '"', text)

        return text.strip()
