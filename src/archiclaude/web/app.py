"""FastAPI application for ArchiClaw."""

from fastapi import FastAPI, UploadFile
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="ArchiClaw", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/upload")
async def upload_dxf(file: UploadFile):
    """Upload a DXF file and return its content as text."""
    content = await file.read()
    return {"filename": file.filename, "content": content.decode("utf-8", errors="replace")}
