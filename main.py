import os
import uuid
from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Depends
from sqlalchemy.orm import Session
from dotenv import load_dotenv

load_dotenv()

# Import database components and the celery task
from database import SessionLocal, AnalysisJob, create_db_and_tables
from celery_worker import process_document_task

# Create database tables on startup
create_db_and_tables()

app = FastAPI(title="Financial Document Analyzer API v3 (DB Integrated)")

# Dependency to get a database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/analyze/")
async def analyze_document_endpoint(
    query: str = Form("Provide a detailed analysis, recommendation, and risk assessment."),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Uploads a file, creates a job in the DB, and starts the analysis."""
    try:
        file_path = f"data/uploaded_{uuid.uuid4()}_{file.filename}"
        os.makedirs("data", exist_ok=True)

        with open(file_path, "wb") as buffer:
            buffer.write(await file.read())

        # Create a new job entry in the database
        new_job = AnalysisJob(file_path=file_path, query=query)
        db.add(new_job)
        db.commit()
        db.refresh(new_job) # To get the generated ID

        # Send the job to the Celery worker
        process_document_task.delay(job_id=new_job.id, query=query, file_path=file_path)

        return {
            "status": "success",
            "message": "Analysis job has been submitted.",
            "job_id": new_job.id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/status/{job_id}")
async def get_job_status(job_id: str, db: Session = Depends(get_db)):
    """Endpoint to check the status and result of an analysis job."""
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return {
        "job_id": job.id,
        "status": job.status,
        "created_at": job.created_at,
        "updated_at": job.updated_at,
        "result": job.result
    }