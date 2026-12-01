import io
from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, UnidentifiedImageError
from catalog import ROOT, build
from retrieval import rank

app = FastAPI(title="VisionAI")
items = build()
app.mount("/catalog",StaticFiles(directory=ROOT),name="catalog")

@app.get("/")
def home():
    return FileResponse("index.html")

@app.get("/items")
def catalog():
    return items

@app.get("/search")
def search(q:str=Query(min_length=1,max_length=300)):
    return rank(text=q)[:6]

@app.get("/related/{key}")
def related(key:str):
    if key not in {p["id"] for p in items}:
        raise HTTPException(404,"Unknown product")
    return rank(related=key)[:6]

@app.post("/image")
async def search_image(file:UploadFile=File(...)):
    raw = await file.read(5_000_001)
    if len(raw)>5_000_000:
        raise HTTPException(413,"Choose an image under 5 MB")
    try:
        im = Image.open(io.BytesIO(raw))
        if im.width*im.height>12_000_000:
            raise HTTPException(413,"Choose an image under 12 megapixels")
        rgb = im.convert("RGB")
    except (UnidentifiedImageError,OSError,Image.DecompressionBombError) as exc:
        raise HTTPException(422,"Unsupported image") from exc
    from starlette.concurrency import run_in_threadpool
    return await run_in_threadpool(lambda:rank(image=rgb)[:6])

@app.get("/ui.js")
def ui():
    return FileResponse("ui.js",media_type="application/javascript")
