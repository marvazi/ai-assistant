from typing import Annotated

from fastapi import APIRouter, Depends
from langchain_google_genai import ChatGoogleGenerativeAI
from sqlalchemy.orm import Session

from app.ai.llm import get_llm
from app.db.session import get_db
from app.schemas.ask import ChatRequest, ChatResponse
from app.services.chat import answer

router = APIRouter()

@router.post("/ask")
def ask(
        payload:ChatRequest,
        llm: Annotated[ChatGoogleGenerativeAI, Depends(get_llm)],
        db:Annotated[Session, Depends(get_db)]
):
    return ChatResponse(answer=answer(db,payload.question,llm))