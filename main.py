from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import aiofiles
import os
import uuid
import json
from datetime import datetime
from pathlib import Path

# ── Config ──────────────────────────────────────────────────────────────
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
META_FILE  = Path("metadata.json")
MAX_SIZE_MB = 50

app = FastAPI(
    title="File Processing API",
    description="Upload, store, list, and download any file type.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Helpers ──────────────────────────────────────────────────────────────
def load_meta() -> dict:
    if META_FILE.exists():
        return json.loads(META_FILE.read_text())
    return {}

def save_meta(meta: dict):
    META_FILE.write_text(json.dumps(meta, indent=2))

def human_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"

# ── Routes ───────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "File Processing API is running 🚀"}


@app.post("/upload", tags=["Files"])
async def upload_file(file: UploadFile = File(...)):
    """Upload any file. Returns a unique file_id for later use."""

    content = await file.read()
    size_mb = len(content) / (1024 * 1024)

    if size_mb > MAX_SIZE_MB:
        raise HTTPException(400, f"File too large. Max allowed: {MAX_SIZE_MB} MB")

    file_id   = str(uuid.uuid4())
    extension = Path(file.filename).suffix
    stored_name = f"{file_id}{extension}"
    dest = UPLOAD_DIR / stored_name

    async with aiofiles.open(dest, "wb") as f:
        await f.write(content)

    meta = load_meta()
    meta[file_id] = {
        "file_id":      file_id,
        "original_name": file.filename,
        "stored_name":   stored_name,
        "content_type":  file.content_type,
        "size_bytes":    len(content),
        "size_human":    human_size(len(content)),
        "uploaded_at":   datetime.utcnow().isoformat() + "Z",
    }
    save_meta(meta)

    return {
        "success":  True,
        "file_id":  file_id,
        "filename": file.filename,
        "size":     human_size(len(content)),
        "message":  "File uploaded successfully.",
    }


@app.get("/files", tags=["Files"])
def list_files(
    page: int  = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
):
    """List all uploaded files with pagination."""
    meta   = load_meta()
    items  = list(meta.values())
    total  = len(items)
    start  = (page - 1) * limit
    paged  = items[start : start + limit]

    return {
        "total": total,
        "page":  page,
        "limit": limit,
        "files": paged,
    }


@app.get("/files/{file_id}", tags=["Files"])
def get_file_info(file_id: str):
    """Get metadata for a specific file."""
    meta = load_meta()
    if file_id not in meta:
        raise HTTPException(404, "File not found.")
    return meta[file_id]


@app.get("/download/{file_id}", tags=["Files"])
def download_file(file_id: str):
    """Download a file by its file_id."""
    meta = load_meta()
    if file_id not in meta:
        raise HTTPException(404, "File not found.")

    info = meta[file_id]
    path = UPLOAD_DIR / info["stored_name"]

    if not path.exists():
        raise HTTPException(410, "File no longer exists on disk.")

    return FileResponse(
        path=str(path),
        filename=info["original_name"],
        media_type=info["content_type"],
    )


@app.delete("/files/{file_id}", tags=["Files"])
def delete_file(file_id: str):
    """Permanently delete a file."""
    meta = load_meta()
    if file_id not in meta:
        raise HTTPException(404, "File not found.")

    info = meta[file_id]
    path = UPLOAD_DIR / info["stored_name"]
    if path.exists():
        path.unlink()

    del meta[file_id]
    save_meta(meta)

    return {"success": True, "message": f"File '{info['original_name']}' deleted."}


@app.get("/stats", tags=["Health"])
def storage_stats():
    """Overall storage usage stats."""
    meta  = load_meta()
    total_bytes = sum(v["size_bytes"] for v in meta.values())
    return {
        "total_files":   len(meta),
        "total_storage": human_size(total_bytes),
        "storage_bytes": total_bytes,
    }
