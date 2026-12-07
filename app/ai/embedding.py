import os
import types
from enum import StrEnum

from google import genai
from google.genai import types
from app.config import settings
from main import DIMENSION


class EmbeddingTaskType(StrEnum):
    RETRIEVAL_DOCUMENT = "RETRIEVAL_DOCUMENT"
    RETRIEVAL_QUERY = "RETRIEVAL_QUERY"

def embed(texts:list[str], task_type:EmbeddingTaskType) -> list[list[float]]:
    with genai.Client(api_key=settings.gemini_api_key) as client:
        response = client.models.embed_content(
            model=settings.embedding_model,
            contents=texts,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=settings.embedding_dimensions
            )
        )
    return [embeddins.values for embeddins in response.embeddings]