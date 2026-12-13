from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from ocr_core import read_prescription
from search_core import search

app = FastAPI(title="Medicine Finder API")
MAX_BYTES = 5 * 1024 * 1024


@app.get("/")
def home():
    return FileResponse("index.html")


@app.get("/search")
def search_medicine(
    q: str = Query(..., min_length=2),
    limit: int = Query(8, ge=1, le=10),
    form: str | None = None,
):
    return search(q, limit, form)


@app.post("/ocr")
def ocr(file: UploadFile = File(...)):
    if not (file.content_type or "").startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload an image file.")
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="Image is too large (max 5 MB).")
    try:
        lines = read_prescription(data)
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read that image.")
    return {"lines": lines}