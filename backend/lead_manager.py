
import csv
import uuid
from pathlib import Path
from datetime import datetime, timedelta


# Locate the main project data folder
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LEADS_FILE = DATA_DIR / "leads.csv"


def save_lead(name, email, business_type, message, analysis):

    # Create data folder if it doesn't exist
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Generate unique lead ID
    lead_id = str(uuid.uuid4())

    # Calculate follow-up date
    follow_up_days = int(analysis.get("follow_up_days", 3))
    follow_up_date = (
        datetime.now() + timedelta(days=follow_up_days)
    ).date().isoformat()

    # Prepare customer information
    lead = {
        "lead_id": lead_id,
        "customer_name": name,
        "email": email,
        "business_type": business_type,
        "enquiry": message,
        "intent": analysis.get("intent", ""),
        "lead_temperature": analysis.get("lead_temperature", ""),
        "summary": analysis.get("summary", ""),
        "recommended_reply": analysis.get("recommended_reply", ""),
        "follow_up_days": follow_up_days,
        "follow_up_date": follow_up_date,
        "status": "New",
        "owner_reminder_sent": "No",
        "customer_followup_sent": "No",
        "created_at": datetime.now().isoformat()
    }

    # Check whether CSV file already exists
    file_exists = LEADS_FILE.exists()

    # Save lead into CSV
    with open(
        LEADS_FILE,
        mode="a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=lead.keys()
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow(lead)

    return lead
