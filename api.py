from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from search_core import search

app = FastAPI(title="Medicine Finder API")


@app.get("/")
def home():
    return FileResponse("index.html")


@app.get("/search")
def search_medicine(q: str = Query(..., min_length=2), limit: int = Query(5, ge=1, le=10)):
    return search(q, limit)