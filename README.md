# Artwork Recommender System

A FastAPI service that recommends artworks by keyword scoring. 
---

## Zero to working demo (no MongoDB needed)

1. Clone the project at https://github.com/jane0x5a/Painting-Recommendation
2. Install dependencies: `pip install -r requirements.txt`
3. Run: `python main.py`
4. Hit the health check: `curl http://localhost:8000/health`
5. Try a recommendation: `curl -X POST http://localhost:8000/recommend -H "Content-Type: application/json" -d '{"query":"impressionism water"}'`
6. Done — the fallback artwork list is used automatically when MongoDB is not configured

---

## Running

**Locally**
```bash
pip install -r requirements.txt
python main.py
```

**Tests**
```bash
python -m pytest tests/ -v
```

---

## Environment variables

### Required for basic demo
None. The API runs and recommends from a built-in fallback list without any configuration.

### Optional — MongoDB

| Variable | Description |
|---|---|
| `MONGODB_URI` | Full connection string, e.g. `mongodb+srv://user:pass@cluster.mongodb.net/` |
| `MONGODB_DB` | Database name, e.g. `mydb` |

**If not set:**
- `GET /db/status` → `{"connected": false}`
- `POST /recommend` → uses the built-in 10-artwork fallback list (fully functional)
- `POST /admin/artworks` → `503 Database not configured`

**If set:** `/recommend` pulls up to 200 artworks from the `artworks` collection in MongoDB and ranks them. Seed the collection first (see below).

### Optional — Admin token

| Variable | Description |
|---|---|
| `ADMIN_TOKEN` | Arbitrary secret string used to protect `POST /admin/artworks` |

If not set, all requests to `/admin/artworks` return `401`.

### Local `.env` (recommended)
Create a `.env` file in the project root (see `.env.example`) and set variables there.
Do not commit `.env` to Git.

---

## Seeding MongoDB

Only relevant if `MONGODB_URI` and `MONGODB_DB` are configured. Inserts 22 sample artworks; safe to run multiple times (skips existing docs).

```bash
python scripts/seed.py
```

Output:
```
Inserted: 22  Already existed (skipped): 0
```

---

## API reference

### `GET /health`
```bash
curl http://localhost:8000/health
# {"status":"ok"}
```

### `GET /db/status`
```bash
curl http://localhost:8000/db/status
# {"connected":false}   # MongoDB not configured
# {"connected":true}    # MongoDB reachable
```

### `POST /recommend`

Body: `{"query": "<string, min 3 chars>"}`

Returns top 5 artworks scored by keyword match against title, artist, and tags.

```bash
# Success
curl -X POST http://localhost:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{"query": "impressionism water"}'
# {"query":"impressionism water","results":[{"id":7,"title":"Water Lilies",...},…]}

# Query too short → 422
curl -X POST http://localhost:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{"query": "ab"}'
# {"detail":"Value error, query must be at least 3 characters long"}
```

### `POST /admin/artworks`

Requires `X-Admin-Token` header matching the `ADMIN_TOKEN` secret. Returns `201` on success.

```bash
# Success
curl -X POST http://localhost:8000/admin/artworks \
  -H "Content-Type: application/json" \
  -H "X-Admin-Token: your-secret" \
  -d '{"title":"Nighthawks","artist":"Edward Hopper","year":1942,"tags":["american","realism","night","diner"]}'
# {"id":"<mongo_object_id>"}

# Missing or wrong token → 401
curl -X POST http://localhost:8000/admin/artworks \
  -H "Content-Type: application/json" \
  -d '{"title":"Test","artist":"Tester"}'
# {"detail":"Invalid or missing X-Admin-Token"}

# MongoDB not configured → 503
# (valid token, but MONGODB_URI/MONGODB_DB not set)
# {"detail":"MongoDB is not configured"}
```

---

## Project structure

```
main.py                  # FastAPI app, endpoints, DB connection
services/
  recommender.py         # Scoring/ranking logic + fallback artwork list
scripts/
  seed.py                # Seeds MongoDB with 22 sample artworks
tests/
  test_api.py            # Pytest tests (no MongoDB required)
requirements.txt
```
