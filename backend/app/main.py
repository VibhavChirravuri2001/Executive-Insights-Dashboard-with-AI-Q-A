from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import exports, metrics, qna, saved_views

app = FastAPI(
    title="Loyalty Performance Insights API",
    version="0.1.0",
    description="Analytics APIs and guarded Q&A for airline loyalty executives.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(metrics.router, prefix="/api", tags=["metrics"])
app.include_router(qna.router, prefix="/api", tags=["qna"])
app.include_router(exports.router, prefix="/api", tags=["exports"])
app.include_router(saved_views.router, prefix="/api", tags=["saved-views"])


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
