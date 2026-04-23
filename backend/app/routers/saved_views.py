from uuid import uuid4

from fastapi import APIRouter, HTTPException

from app.models import SavedView, SavedViewIn

router = APIRouter()

SAVED_VIEWS: dict[str, SavedView] = {}


@router.get("/saved-views")
def list_saved_views() -> list[SavedView]:
    return list(SAVED_VIEWS.values())


@router.post("/saved-views", status_code=201)
def create_saved_view(payload: SavedViewIn) -> SavedView:
    saved_view = SavedView(id=str(uuid4()), **payload.model_dump())
    SAVED_VIEWS[saved_view.id] = saved_view
    return saved_view


@router.delete("/saved-views/{view_id}", status_code=204)
def delete_saved_view(view_id: str) -> None:
    if view_id not in SAVED_VIEWS:
        raise HTTPException(status_code=404, detail="Saved view not found")
    del SAVED_VIEWS[view_id]
