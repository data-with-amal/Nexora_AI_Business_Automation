import os
import secrets

from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, EmailStr

from backend.email_notifier import send_lead_notification
from backend.ai_processor import analyze_enquiry
from backend.lead_manager import save_lead
from backend.followup_runner import run_followups

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# Initialize FastAPI
app = FastAPI(
    title="Nexora AI Business Automation",
    description="AI-powered customer enquiry and lead management system",
    version="1.0.0"
)


# Customer enquiry data model
class CustomerEnquiry(BaseModel):
    name: str
    email: EmailStr
    business_type: str
    message: str


# Home route
@app.get("/")
def home():
    return {
        "message": "Welcome to Nexora AI Business Automation!",
        "status": "Running"
    }


# Health check API
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }


# Customer enquiry API
@app.post("/enquiries")
def create_enquiry(enquiry: CustomerEnquiry):

    return {
        "success": True,
        "message": "Customer enquiry received successfully!",
        "customer": enquiry.name,
        "email": enquiry.email,
        "business_type": enquiry.business_type,
        "enquiry": enquiry.message
    }


@app.post("/analyze-enquiry")
def analyze_customer_enquiry(enquiry: CustomerEnquiry):

    # Step 1: Analyze enquiry using Groq AI
    result = analyze_enquiry(
        name=enquiry.name,
        business_type=enquiry.business_type,
        message=enquiry.message
    )

    # Step 2: Save customer in CRM
    lead = save_lead(
        name=enquiry.name,
        email=enquiry.email,
        business_type=enquiry.business_type,
        message=enquiry.message,
        analysis=result
    )

    # Send business owner notification
    email_result = send_lead_notification(lead)

    # Step 3: Return result
    return {
    "success": True,
    "message": "Enquiry processed successfully!",
    "ai_analysis": result,
    "crm_lead": lead,
    "email_notification": email_result
}
    
@app.get("/verify-api-key")
def verify_api_key(
    x_api_key: str = Header(...)
):
    expected_key = os.getenv("FOLLOWUP_API_KEY")

    if not expected_key or not secrets.compare_digest(
        x_api_key, expected_key
    ):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized"
        )

    return {
        "success": True,
        "message": "API authentication successful!"
    }


@app.post("/run-followups")
def trigger_followups(
    x_api_key: str = Header(...)
):
    expected_key = os.getenv("FOLLOWUP_API_KEY")

    if not expected_key or not secrets.compare_digest(
        x_api_key, expected_key
    ):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized"
        )

    # Execute dry-run and capture the report
    result = run_followups(dry_run=True)

    return {
        "success": True,
        "message": "Follow-up dry-run executed successfully.",
        "report": result
    }
