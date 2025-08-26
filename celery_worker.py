import os
from celery import Celery
from dotenv import load_dotenv

load_dotenv()

from crewai import Crew, Process
from agents import financial_analyst, investment_advisor, risk_assessor
from task import analyze_document, recommend_investment, assess_risk

# Import database components
from database import SessionLocal, AnalysisJob

REDIS_URL = "redis://localhost:6379/0"
celery_app = Celery("tasks", broker=REDIS_URL, backend=REDIS_URL)

@celery_app.task
def process_document_task(job_id: str, query: str, file_path: str):
    """A Celery task to run the crew and update the database."""
    
    db = SessionLocal()
    try:
        # Find the job in the database
        job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
        if not job:
            print(f"Error: Job with ID {job_id} not found.")
            return

        # Update status to PROCESSING
        job.status = "PROCESSING"
        db.commit()
        print(f"Processing job {job_id} for file: {file_path}")

        # Initialize and run the crew
        financial_crew = Crew(
            agents=[financial_analyst, investment_advisor, risk_assessor],
            tasks=[analyze_document, recommend_investment, assess_risk],
            process=Process.sequential
        )
        crew_result = financial_crew.kickoff(inputs={'query': query, 'file_path': file_path})
        
        # Update job with the final result and set status to SUCCESS
        job.result = str(crew_result)
        job.status = "SUCCESS"
        db.commit()
        print(f"Job {job_id} finished successfully.")

    except Exception as e:
        # If an error occurs, update the job status to FAILED
        print(f"Error processing job {job_id}: {e}")
        job.status = "FAILED"
        job.result = str(e)
        db.commit()
    
    finally:
        # Clean up files
        if os.path.exists(file_path): os.remove(file_path)
        if os.path.exists("financial_analysis.txt"): os.remove("financial_analysis.txt")
        if os.path.exists("investment_recommendation.txt"): os.remove("investment_recommendation.txt")
        if os.path.exists("risk_assessment.txt"): os.remove("risk_assessment.txt")
        
        db.close()