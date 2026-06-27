from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import shutil, os, uuid, tempfile
from converters import convert_file

app = FastAPI(title="ConvertPro API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, set to your frontend URL
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = tempfile.mkdtemp()

@app.get("/")
def root():
    return {"status": "ConvertPro API running ✅"}

@app.post("/convert")
async def convert(
    file: UploadFile = File(...),
    target_format: str = "pdf"   # e.g. "pdf", "docx", "xlsx", "png"
):
    # Save uploaded file
    ext = os.path.splitext(file.filename)[1].lower()
    input_id = str(uuid.uuid4())
    input_path = os.path.join(UPLOAD_DIR, f"{input_id}{ext}")

    with open(input_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # Convert
    try:
        output_path = convert_file(input_path, target_format, UPLOAD_DIR)
    except Exception as e:
        os.remove(input_path)
        raise HTTPException(status_code=400, detail=str(e))

    # Clean up input
    os.remove(input_path)

    output_name = os.path.splitext(file.filename)[0] + f"_converted.{target_format}"

    return FileResponse(
        output_path,
        media_type="application/octet-stream",
        filename=output_name,
        background=None
    )

@app.get("/formats")
def supported_formats():
    return {
        "conversions": [
            {"from": "pdf",  "to": ["docx", "xlsx", "png", "jpg"]},
            {"from": "docx", "to": ["pdf"]},
            {"from": "doc",  "to": ["pdf"]},
            {"from": "xlsx", "to": ["pdf"]},
            {"from": "xls",  "to": ["pdf"]},
            {"from": "pptx", "to": ["pdf"]},
            {"from": "png",  "to": ["pdf"]},
            {"from": "jpg",  "to": ["pdf"]},
            {"from": "jpeg", "to": ["pdf"]},
            {"from": "webp", "to": ["pdf"]},
        ]
    }
