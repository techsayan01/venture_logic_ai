from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from agents.workflows import Orchestrator
import uuid
from typing import Dict, Any

router = APIRouter()

# In-memory store for reports (replace with DB in production)
# Structure: { report_id: { status: "PENDING"|"COMPLETED"|"FAILED", data: ... } }
REPORT_STORE = {}

class ValidateRequest(BaseModel):
    text_content: str
    venture_name: str = "Untitled Venture"

async def run_validation_task(report_id: str, text: str):
    """Background task to run orchestration"""
    REPORT_STORE[report_id]["status"] = "PROCESSING"
    try:
        orchestrator = Orchestrator()
        result = await orchestrator.run_pipeline(text)
        
        if result["status"] == "success":
            REPORT_STORE[report_id]["status"] = "COMPLETED"
            REPORT_STORE[report_id]["data"] = result["report"]
        else:
            REPORT_STORE[report_id]["status"] = "FAILED"
            REPORT_STORE[report_id]["error"] = result.get("error", "Unknown error")
            
    except Exception as e:
        REPORT_STORE[report_id]["status"] = "FAILED"
        REPORT_STORE[report_id]["error"] = str(e)

@router.post("/validate")
async def validate_venture(request: ValidateRequest, background_tasks: BackgroundTasks):
    """
    Starts the validation process in the background.
    Returns a report_id to poll.
    """
    report_id = str(uuid.uuid4())
    REPORT_STORE[report_id] = {
        "status": "PENDING",
        "venture_name": request.venture_name,
        "created_at": str(uuid.uuid4()) # Timestamp placeholder
    }
    
    background_tasks.add_task(run_validation_task, report_id, request.text_content)
    
    return {"report_id": report_id, "status": "PENDING"}

@router.get("/report/{report_id}")
async def get_report(report_id: str):
    """
    Polls the status of a validation report.
    """
    if report_id not in REPORT_STORE:
        raise HTTPException(status_code=404, detail="Report not found")
        
    return REPORT_STORE[report_id]
