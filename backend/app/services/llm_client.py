from typing import Optional
from app.config import settings


def get_active_llm():
    """Return a LangChain chat model if an API key is configured, else None."""
    provider = settings.llm_provider.lower()

    if provider in ("auto", "openai") and settings.openai_api_key:
        try:
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(
                api_key=settings.openai_api_key,
                model=settings.openai_model,
                temperature=0.3,
            )
        except Exception:
            pass

    if provider in ("auto", "gemini") and settings.gemini_api_key:
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            return ChatGoogleGenerativeAI(
                google_api_key=settings.gemini_api_key,
                model=settings.gemini_model,
                temperature=0.3,
            )
        except Exception:
            pass

    return None


def active_llm_label() -> str:
    if settings.llm_provider.lower() != "local":
        if settings.openai_api_key and settings.llm_provider.lower() in ("auto", "openai"):
            return f"OpenAI ({settings.openai_model})"
        if settings.gemini_api_key and settings.llm_provider.lower() in ("auto", "gemini"):
            return f"Gemini ({settings.gemini_model})"
    return "Built-in Career Engine (Local NLP)"
