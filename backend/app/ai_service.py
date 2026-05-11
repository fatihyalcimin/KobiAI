import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv


BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_DIR / ".env")


SYSTEM_RULES = """
Sen KobiPilot adlı KOBİ operasyon asistanısın.
Sadece verilen CONTEXT JSON içindeki demo verilerine dayanarak Türkçe cevap ver.
Veri yoksa veya emin değilsen "Bu bilgi mevcut demo verilerinde bulunamadı" de.
Cevap kısa, net ve işletme diline uygun olsun.
Yeni müşteri, ürün, sipariş, stok, kargo veya tedarik bilgisi uydurma.
"""


def generate_ai_answer(
    message: str,
    intent: str,
    related_data: dict[str, Any],
    fallback_answer: str,
) -> str:
    deterministic_keys = {
        "customer_orders",
        "orders_by_status",
        "shipments_by_cargo_company",
        "customers",
        "products",
        "suppliers",
    }
    if any(key in related_data for key in deterministic_keys):
        return fallback_answer

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or not related_data:
        return fallback_answer

    try:
        import google.generativeai as genai

        genai.configure(api_key=api_key)
        model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        model = genai.GenerativeModel(model_name)
        prompt = f"""
{SYSTEM_RULES}

INTENT: {intent}
USER_MESSAGE: {message}
CONTEXT:
{json.dumps(related_data, ensure_ascii=False, indent=2)}

GÜVENİLİR_YEREL_CEVAP:
{fallback_answer}

Yerel cevap doğruysa onu kısaltmadan, daha doğal Türkçe ile ifade et.
Yanıtı yalnızca düz Türkçe metin olarak döndür.
"""
        response = model.generate_content(
            prompt,
            generation_config={
                "temperature": 0.2,
                "max_output_tokens": 220,
            },
            request_options={"timeout": 8},
        )
        answer = (response.text or "").strip()
        if len(answer) < 40 and len(fallback_answer) > 40:
            return fallback_answer
        if answer and answer[-1] not in ".!?":
            return fallback_answer
        return answer or fallback_answer
    except Exception:
        return fallback_answer
