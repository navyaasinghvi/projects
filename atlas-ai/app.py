from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from engine import BRIEF, report

app = FastAPI(title="Atlas AI")
class Request(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    document: str = Field(min_length=1, max_length=50000)

@app.get("/")
def home():
    return FileResponse("index.html")

@app.get("/sample")
def sample():
    return {"document": BRIEF}

@app.post("/report")
def generate(body: Request):
    if not body.question.strip() or not body.document.strip():
        raise HTTPException(422, "Enter a question and a document")
    try:
        return report(body.question, body.document)
    except (ValueError, KeyError, IndexError) as exc:
        raise HTTPException(502, "Model returned invalid evidence. Retry the report.") from exc

@app.get("/ui.js")
def ui():
    return FileResponse("ui.js",media_type="application/javascript")
