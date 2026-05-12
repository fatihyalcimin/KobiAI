import json
import logging
import os
from pathlib import Path
from typing import Any
from urllib import error, request

from dotenv import load_dotenv


BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_DIR / ".env")
logger = logging.getLogger(__name__)
DEFAULT_OPENAI_API_URL = "https://skystudio.skymod.tech/api/workflow/llm/v1/"
DEFAULT_OPENAI_MODEL = "gpt-5.4"


SYSTEM_RULES = """
Sen KobiPilot adlı KOBİ operasyon asistanısın.
Yanıt kaynağın yalnızca verilen CONTEXT JSON içindeki demo verileridir.
Kullanıcı hangi alanı soruyorsa sadece o alanı cevapla; ilgisiz stok, fiyat,
tedarikçi, müşteri veya sipariş detaylarını ekleme.
Veri yoksa veya emin değilsen yalnızca "Bu bilgi mevcut demo verilerinde bulunamadı." de.
Yeni müşteri, ürün, sipariş, stok, kargo veya tedarik bilgisi uydurma.
Cevap Türkçe, net ve kullanıcının istediği kapsam kadar olsun; liste istenirse kısa liste ver.
"""


class LLMServiceError(RuntimeError):
    def __init__(self, message: str, code: str = "llm_error") -> None:
        super().__init__(message)
        self.code = code


def _require_api_key() -> str:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key or api_key == "your_openai_api_key_here":
        raise LLMServiceError(
            "OpenAI API anahtarı bulunamadı. backend/.env içinde OPENAI_API_KEY değerini kontrol edin.",
            "openai_api_key_missing",
        )
    return api_key


def _request_timeout_seconds() -> int:
    raw_value = os.getenv("OPENAI_TIMEOUT_SECONDS", "30").strip()
    try:
        return max(10, int(raw_value))
    except ValueError:
        return 30


def _llm_api_url() -> str:
    configured_url = os.getenv("OPENAI_API_URL", "").strip()
    if configured_url:
        return configured_url

    return os.getenv("OPENAI_BASE_URL", DEFAULT_OPENAI_API_URL).strip() or DEFAULT_OPENAI_API_URL


def _response_text(response_payload: dict[str, Any]) -> str:
    output_text = response_payload.get("output_text")
    if isinstance(output_text, str) and output_text.strip():
        return output_text.strip()

    choices = response_payload.get("choices") or []
    for choice in choices:
        if not isinstance(choice, dict):
            continue
        message = choice.get("message") or {}
        content = message.get("content")
        if isinstance(content, str) and content.strip():
            return content.strip()
        if isinstance(content, list):
            joined = "".join(
                str(part.get("text", "") or "")
                for part in content
                if isinstance(part, dict)
            ).strip()
            if joined:
                return joined
        text = choice.get("text")
        if isinstance(text, str) and text.strip():
            return text.strip()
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

    model_name = os.getenv("OPENAI_MODEL", DEFAULT_OPENAI_MODEL).strip() or DEFAULT_OPENAI_MODEL
    context = related_data or {"data_status": "no_matching_demo_data"}
    prompt = f"""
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
- CONTEXT.computed_answer varsa bunu ana doğruluk kaynağı kabul et; veri varken bulunamadı deme.
- ANSWER_FOCUS dışına çıkma.
- Bir kargo sorusunda kargo şirketi, durum ve takip numarası yeterliyse başka detay ekleme.
- Bir stok/adet sorusunda sadece stok miktarı, birim ve kritik/yeterli bilgisini ver.
- Birden fazla kayıt varsa soruyla doğrudan ilişkili sonuçları kısa ve okunur listele.
- CONTEXT içinde açıkça bulunmayan alan için "Bu bilgi mevcut demo verilerinde bulunamadı." de.

Yalnızca son kullanıcıya gösterilecek cevabı yaz.
"""
    payload = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": SYSTEM_RULES.strip()},
            {"role": "user", "content": prompt.strip()},
        ],
        "temperature": 0,
        "top_p": 0.2,
        "max_tokens": 700,
    }
    request_body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    chat_request = request.Request(
        _llm_api_url(),
        data=request_body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )

    try:
        with request.urlopen(chat_request, timeout=_request_timeout_seconds()) as response:
            response_payload = json.loads(response.read().decode("utf-8"))
    except error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        if exc.code == 429 or "quota" in detail.lower():
            logger.warning("OpenAI-compatible LLM kotası aşıldı: %s", detail)
            raise LLMServiceError(
                "LLM kotası dolmuş görünüyor. API kotasını veya OPENAI_MODEL ayarını kontrol edin.",
                "llm_quota_exceeded",
            ) from exc
        logger.exception("OpenAI-compatible LLM isteği başarısız oldu: %s", detail)
        raise LLMServiceError(
            "LLM bağlantısı cevap veremedi. API anahtarı, model adı ve ağ bağlantısını kontrol edin.",
            "llm_request_failed",
        ) from exc
    except (error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        logger.exception("OpenAI-compatible LLM isteği başarısız oldu: %s", exc)
        raise LLMServiceError(
            "LLM bağlantısı cevap veremedi. API anahtarı, model adı ve ağ bağlantısını kontrol edin.",
            "llm_request_failed",
        ) from exc

    answer = _response_text(response_payload)
    if not answer:
        raise LLMServiceError("LLM boş cevap döndürdü.", "llm_empty_response")
    if len(answer) > 4000:
        raise LLMServiceError("LLM beklenenden uzun cevap döndürdü.", "llm_response_too_long")
    return answer, model_name
