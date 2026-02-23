import logging
import os
from fastapi import FastAPI, Header
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, field_validator
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, PyMongoError

from services.recommender import ARTWORKS, rank

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("app")

app = FastAPI()

_mongo_client: MongoClient | None = None


def get_mongo_client() -> MongoClient | None:
    global _mongo_client
    if _mongo_client is None:
        uri = os.environ.get("MONGODB_URI")
        if uri:
            _mongo_client = MongoClient(uri, serverSelectionTimeoutMS=3000)
    return _mongo_client


def fetch_candidates() -> list[dict]:
    client = get_mongo_client()
    if client is None:
        return []
    db_name = os.environ.get("MONGODB_DB")
    if not db_name:
        return []
    docs = client[db_name]["artworks"].find({}, {"_id": 1, "title": 1, "artist": 1, "tags": 1}, limit=200)
    return [
        {"id": str(d["_id"]), "title": d.get("title", ""), "artist": d.get("artist", ""), "tags": d.get("tags", [])}
        for d in docs
    ]


class ArtworkIn(BaseModel):
    title: str
    artist: str
    year: int | None = None
    tags: list[str] = []


class RecommendRequest(BaseModel):
    query: str

    @field_validator("query")
    @classmethod
    def query_must_be_meaningful(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 3:
            raise ValueError("query must be at least 3 characters long")
        return v


class RecommendResult(BaseModel):
    id: int | str
    title: str
    artist: str
    score: int


class RecommendResponse(BaseModel):
    query: str
    results: list[RecommendResult]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/db/status")
def db_status():
    client = get_mongo_client()
    if client is None:
        return {"connected": False}
    try:
        client.admin.command("ping")
        return {"connected": True}
    except ConnectionFailure:
        return {"connected": False}


@app.post("/recommend", response_model=RecommendResponse)
def recommend(body: RecommendRequest) -> RecommendResponse:
    candidates = fetch_candidates() or ARTWORKS
    results = rank(candidates, body.query)
    logger.info(
        "query=%r candidate_count=%d top5_ids=%s",
        body.query,
        len(candidates),
        [r["id"] for r in results],
    )
    return RecommendResponse(query=body.query, results=results)


@app.post("/admin/artworks", status_code=201)
def admin_insert_artwork(
    body: ArtworkIn,
    x_admin_token: str | None = Header(default=None),
):
    admin_token = os.environ.get("ADMIN_TOKEN")
    if not admin_token or x_admin_token != admin_token:
        return JSONResponse(status_code=401, content={"detail": "Invalid or missing X-Admin-Token"})

    client = get_mongo_client()
    db_name = os.environ.get("MONGODB_DB")
    if client is None or not db_name:
        return JSONResponse(status_code=503, content={"detail": "MongoDB is not configured"})

    try:
        result = client[db_name]["artworks"].insert_one(body.model_dump())
    except PyMongoError as exc:
        logger.error("admin insert failed: %s", exc)
        return JSONResponse(status_code=503, content={"detail": "Database error"})

    return {"id": str(result.inserted_id)}


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    errors = exc.errors()
    first = errors[0] if errors else {}
    msg = first.get("msg", "Invalid request")
    return JSONResponse(status_code=422, content={"detail": msg})


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
