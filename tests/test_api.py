from fastapi.testclient import TestClient
from main import app
import os
import shutil

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "version": "1.0.0"}

def test_upload_txt_file():
    # Create a dummy file
    filename = "test_upload.txt"
    with open(filename, "w") as f:
        f.write("This is a test startup pitch content.")
        
    try:
        with open(filename, "rb") as f:
            response = client.post(
                "/api/upload",
                files={"file": (filename, f, "text/plain")}
            )
            
        assert response.status_code == 200
        data = response.json()
        assert "file_id" in data
        assert data["filename"] == filename
        # Clean up uploaded file from uploads dir if possible, or ignore
    finally:
        if os.path.exists(filename):
            os.remove(filename)

def test_upload_invalid_extension():
    filename = "test.exe"
    with open(filename, "w") as f:
        f.write("Not a pitch deck")
        
    try:
        with open(filename, "rb") as f:
            response = client.post(
                "/api/upload",
                files={"file": (filename, f, "application/octet-stream")}
            )
            
        assert response.status_code == 400
        assert "Invalid file type" in response.json()["detail"]
    finally:
        if os.path.exists(filename):
            os.remove(filename)

def test_validate_endpoint():
    payload = {
        "text_content": "This is a valid pitch text for testing.",
        "venture_name": "TestUnit Co"
    }
    response = client.post("/api/validate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "report_id" in data
    assert data["status"] == "PENDING"
    # return data["report_id"] - Removed return to silence pytest warning

def test_get_report_404():
    response = client.get("/api/report/non-existent-id")
    assert response.status_code == 404

def test_full_flow():
    # 1. Validate - Manually triggered here to get ID
    payload = {
        "text_content": "This is a valid pitch text for testing flow.",
        "venture_name": "TestFlow Co"
    }
    resp = client.post("/api/validate", json=payload)
    report_id = resp.json()["report_id"]
    
    # 2. Poll Report (It might be pending or running, but should exist)
    response = client.get(f"/api/report/{report_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["PENDING", "PROCESSING", "COMPLETED", "FAILED"]
