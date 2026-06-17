# 📁 File Processing API

A production-ready REST API built with **FastAPI** for uploading, storing, listing, and downloading any file type.

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the server
uvicorn main:app --reload --port 8000
```

Then open: **http://localhost:8000/docs** for interactive Swagger UI.

---

## 📡 Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/upload` | Upload any file |
| `GET` | `/files` | List all files (paginated) |
| `GET` | `/files/{file_id}` | Get file metadata |
| `GET` | `/download/{file_id}` | Download a file |
| `DELETE` | `/files/{file_id}` | Delete a file |
| `GET` | `/stats` | Storage statistics |

---

## 🔧 Usage Examples

### Upload a file
```bash
curl -X POST http://localhost:8000/upload \
  -F "file=@/path/to/your/file.pdf"
```

**Response:**
```json
{
  "success": true,
  "file_id": "a1b2c3d4-...",
  "filename": "file.pdf",
  "size": "1.2 MB",
  "message": "File uploaded successfully."
}
```

### List files
```bash
curl http://localhost:8000/files?page=1&limit=10
```

### Download a file
```bash
curl -O -J http://localhost:8000/download/{file_id}
```

### Delete a file
```bash
curl -X DELETE http://localhost:8000/files/{file_id}
```

### Storage stats
```bash
curl http://localhost:8000/stats
```

---

## ⚙️ Configuration

Edit these values in `main.py`:

| Variable | Default | Description |
|----------|---------|-------------|
| `UPLOAD_DIR` | `uploads/` | Where files are stored |
| `MAX_SIZE_MB` | `50` | Max upload size |

---

## 🗂 Project Structure

```
file-api/
├── main.py           # FastAPI app
├── requirements.txt  # Dependencies
├── README.md         # This file
├── metadata.json     # Auto-generated file registry
└── uploads/          # Auto-created storage folder
```
