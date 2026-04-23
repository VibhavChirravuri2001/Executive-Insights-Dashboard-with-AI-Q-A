from fastapi import APIRouter, HTTPException

from app.models import AskRequest, AskResponse
from app.services.qna import answer_question

router = APIRouter()


@router.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    try:
        return answer_question(request)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
