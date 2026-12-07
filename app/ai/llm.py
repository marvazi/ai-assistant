from functools import  cache

from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import settings


@cache
def get_llm():
    return ChatGoogleGenerativeAI(
        model=settings.chat_model,
        api_key=settings.gemini_api_key,
        timeout=60,
        max_retries=0,
    )