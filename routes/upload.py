from fastapi import APIRouter, UploadFile, File, HTTPException
from parsers.document_parser import DocumentParser
import shutil
import os
import uuid

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Uploads a file (PDF/DOCX) and returns the parsed text content ID.
    """
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in [".pdf", ".docx", ".doc", ".txt"]:
        raise HTTPException(status_code=400, detail="Invalid file type. Only PDF and DOCX supported.")

    file_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}{file_ext}")
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Parse immediately for now (or could be async)
        text_content = DocumentParser.parse_file(file_path)
        
        return {
            "file_id": file_id,
            "filename": file.filename,
            "text_content": text_content[:50000] # Return text for preview/debugging, truncated
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
