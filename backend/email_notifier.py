
import os
from pathlib import Path

import resend
from dotenv import load_dotenv


# Load environment variables
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# Resend configuration
resend.api_key = os.getenv("RESEND_API_KEY")
EMAIL_FROM = os.getenv("EMAIL_FROM", "onboarding@resend.dev")
BUSINESS_EMAIL = os.getenv("BUSINESS_EMAIL")


def send_email(to_email, subject, body):
    """Send an email using the Resend API."""

    if not resend.api_key:
        raise ValueError("RESEND_API_KEY is missing.")

    if not EMAIL_FROM:
        raise ValueError("EMAIL_FROM is missing.")

    if not to_email:
        raise ValueError("Recipient email address is missing.")

    result = resend.Emails.send({
        "from": EMAIL_FROM,
        "to": [to_email],
        "subject": subject,
        "text": body
    })

    print("Email successfully accepted by Resend.")

    return {
        "success": True,
        "message": "Email accepted by Resend."
    }


def send_lead_notification(lead):
    """Notify the business owner about a new customer lead."""

    if not BUSINESS_EMAIL:
        raise ValueError("BUSINESS_EMAIL is missing.")

    subject = (
        f"New {lead.get('lead_temperature', 'Warm')} Lead - "
        f"{lead.get('customer_name', 'Customer')}"
    )

    body = f"""
Hello,

A new customer enquiry has been received by Nexora AI Business Automation.

Customer Details
----------------
Name: {lead.get('customer_name', '')}
Email: {lead.get('email', '')}
Business Type: {lead.get('business_type', '')}

Enquiry:
{lead.get('enquiry', '')}

AI Analysis
-----------
Intent: {lead.get('intent', '')}
Lead Temperature: {lead.get('lead_temperature', '')}
Summary: {lead.get('summary', '')}

Recommended Reply:
{lead.get('recommended_reply', '')}

Follow-up Date: {lead.get('follow_up_date', '')}

Please review this lead and take the necessary action.

Regards,
Nexora AI Business Automation
"""

    return send_email(BUSINESS_EMAIL, subject, body)


def send_followup_reminder(lead):
    """Send a follow-up reminder to the business owner."""

    if not BUSINESS_EMAIL:
        raise ValueError("BUSINESS_EMAIL is missing.")

    subject = (
        f"Follow-up Reminder: "
        f"{lead.get('customer_name', 'Customer')}"
    )

    body = f"""
Hello,

This is a reminder to follow up with a customer.

Customer Name: {lead.get('customer_name', '')}
Customer Email: {lead.get('email', '')}
Business Type: {lead.get('business_type', '')}

Enquiry Summary:
{lead.get('summary', '')}

Follow-up Date: {lead.get('follow_up_date', '')}
Lead Status: {lead.get('status', 'New')}

Please contact the customer and update the lead status.

Regards,
Nexora AI Business Automation
"""

    return send_email(BUSINESS_EMAIL, subject, body)


def send_customer_followup(lead):
    """Send a follow-up email to the customer."""

    customer_email = lead.get("email")

    subject = "Following up on your enquiry"

    body = f"""
Hello {lead.get('customer_name', 'there')},

Thank you for contacting us.

We are following up on your recent enquiry regarding:

{lead.get('enquiry', '')}

We would be happy to assist you.

Please let us know if you have any questions or need further information.

Best regards,
Nexora AI Business Automation
"""

    return send_email(customer_email, subject, body)
