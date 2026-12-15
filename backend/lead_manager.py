
from datetime import date, timedelta

from backend.supabase_client import supabase


def save_lead(name, email, business_type, message, analysis):

    # Calculate follow-up date
    follow_up_days = int(analysis.get("follow_up_days", 3))
    follow_up_date = date.today() + timedelta(days=follow_up_days)

    # Prepare lead data
    lead = {
        "customer_name": name,
        "email": email,
        "business_type": business_type,
        "enquiry": message,

        "intent": analysis.get("intent", "Customer enquiry"),
        "lead_temperature": analysis.get("lead_temperature", "Warm"),
        "summary": analysis.get("summary", ""),
        "recommended_reply": analysis.get("recommended_reply", ""),

        "follow_up_days": follow_up_days,
        "follow_up_date": follow_up_date.isoformat(),

        "status": "New",

        "owner_reminder_sent": "No",
        "customer_followup_sent": "No",
        "customer_replied": "No",
        "customer_opted_out": "No"
    }

    # Insert lead into Supabase
    response = (
        supabase
        .table("leads")
        .insert(lead)
        .execute()
    )

    if not response.data:
        raise RuntimeError("Lead could not be saved to Supabase.")

    print("Lead saved successfully in Supabase!")

    return response.data[0]
