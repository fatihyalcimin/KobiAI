import json
import logging
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv


BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_DIR / ".env")
logger = logging.getLogger(__name__)


SYSTEM_RULES = """
Sen KobiPilot adlı KOBİ operasyon asistanısın.
Yanıt kaynağın yalnızca verilen CONTEXT JSON içindeki demo verileridir.
Kullanıcı hangi alanı soruyorsa sadece o alanı cevapla; ilgisiz stok, fiyat,
tedarikçi, müşteri veya sipariş detaylarını ekleme.
Veri yoksa veya emin değilsen yalnızca "Bu bilgi mevcut demo verilerinde bulunamadı." de.
Yeni müşteri, ürün, sipariş, stok, kargo veya tedarik bilgisi uydurma.
Cevap Türkçe, net ve en fazla iki kısa cümle olsun.
"""


class GeminiServiceError(RuntimeError):
    def __init__(self, message: str, code: str = "gemini_error") -> None:
        super().__init__(message)
        self.code = code


def _require_api_key() -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_api_key_here":
        raise GeminiServiceError(
            "Gemini API anahtarı bulunamadı. backend/.env içinde GEMINI_API_KEY değerini kontrol edin.",
            "gemini_api_key_missing",
        )
    return api_key


def _request_timeout_seconds() -> int:
    raw_value = os.getenv("GEMINI_TIMEOUT_SECONDS", "30").strip()
    try:
        return max(10, int(raw_value))
    except ValueError:
        return 30


def _response_text(response: Any) -> str:
    try:
        text = response.text
    except Exception:
        text = ""

    if text:
        return str(text).strip()

    candidates = getattr(response, "candidates", None) or []
    for candidate in candidates:
        content = getattr(candidate, "content", None)
        parts = getattr(content, "parts", None) if content else None
        if not parts:
            continue
        joined = "".join(str(getattr(part, "text", "") or "") for part in parts).strip()
        if joined:
            return joined
    return ""


def _compact_history(history: list[dict[str, str]] | None) -> list[dict[str, str]]:
    if not history:
        return []
    compacted: list[dict[str, str]] = []
    for item in history[-6:]:
        role = item.get("role")
        content = (item.get("content") or "").strip()
        if role in {"user", "assistant"} and content:
            compacted.append({"role": role, "content": content[:500]})
    return compacted


def generate_ai_answer(
    message: str,
    intent: str,
    related_data: dict[str, Any],
    answer_focus: str,
    resolved_query: str | None = None,
    history: list[dict[str, str]] | None = None,
) -> tuple[str, str]:
    api_key = _require_api_key()

    try:
        import google.generativeai as genai
    except ImportError as exc:
        raise GeminiServiceError(
            "Gemini Python paketi yüklü değil. backend içinde `pip install -r requirements.txt` çalıştırın.",
            "gemini_dependency_missing",
        ) from exc

    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"
    context = related_data or {"data_status": "no_matching_demo_data"}
    prompt = f"""
{SYSTEM_RULES}

INTENT: {intent}
USER_MESSAGE: {message}
RESOLVED_QUERY: {resolved_query or message}
ANSWER_FOCUS: {answer_focus}
CONVERSATION_HISTORY:
{json.dumps(_compact_history(history), ensure_ascii=False, indent=2)}
CONTEXT:
{json.dumps(context, ensure_ascii=False, indent=2)}

Kurallar:
- Yanıtı sadece CONTEXT içindeki alanlardan üret.
- ANSWER_FOCUS dışına çıkma.
- Bir kargo sorusunda kargo şirketi, durum ve takip numarası yeterliyse başka detay ekleme.
- Bir stok/adet sorusunda sadece stok miktarı, birim ve kritik/yeterli bilgisini ver.
- Birden fazla kayıt varsa yalnızca soruyla doğrudan ilişkili olanları kısa listele.
- CONTEXT içinde açıkça bulunmayan alan için "Bu bilgi mevcut demo verilerinde bulunamadı." de.

Yalnızca son kullanıcıya gösterilecek cevabı yaz.
"""

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(
            prompt,
            generation_config={
                "temperature": 0,
                "top_p": 0.2,
                "max_output_tokens": 300,
            },
            request_options={"timeout": _request_timeout_seconds()},
        )
    except Exception as exc:
        detail = str(exc)
        if "429" in detail or "quota" in detail.lower():
            logger.warning("Gemini kotası aşıldı: %s", detail)
            raise GeminiServiceError(
                "Gemini kotası dolmuş görünüyor. API kotasını veya GEMINI_MODEL ayarını kontrol edin.",
                "gemini_quota_exceeded",
            ) from exc
        logger.exception("Gemini isteği başarısız oldu: %s", detail)
        raise GeminiServiceError(
            "Gemini bağlantısı cevap veremedi. API anahtarı, model adı ve ağ bağlantısını kontrol edin.",
            "gemini_request_failed",
        ) from exc

    answer = _response_text(response)
    if not answer:
        raise GeminiServiceError("Gemini boş cevap döndürdü.", "gemini_empty_response")
    if len(answer) > 1200:
        raise GeminiServiceError("Gemini beklenenden uzun cevap döndürdü.", "gemini_response_too_long")
    return answer, model_name
