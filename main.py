from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import upload, validate

app = FastAPI(
    title="VentureLogic AI",
    description="Automated Venture Validation Engine",
    version="1.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all for dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(upload.router, prefix="/api", tags=["Upload"])
app.include_router(validate.router, prefix="/api", tags=["Validation"])

@app.get("/")
async def root():
    return {"message": "VentureLogic AI API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}
