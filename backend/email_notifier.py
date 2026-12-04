
import os
import smtplib

from pathlib import Path
from email.message import EmailMessage
from dotenv import load_dotenv


# Load environment variables
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def send_email(to_email, subject, body):

    sender_email = os.getenv("SMTP_EMAIL")
    app_password = os.getenv("SMTP_APP_PASSWORD")

    if not sender_email or not app_password:
        raise ValueError("Gmail SMTP configuration is incomplete.")

    email = EmailMessage()
    email["Subject"] = subject
    email["From"] = sender_email
    email["To"] = to_email
    email.set_content(body)

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(sender_email, app_password)
        server.send_message(email)

    return {
        "success": True,
        "message": "Email sent successfully!"
    }


def send_lead_notification(lead):

    business_email = os.getenv("BUSINESS_EMAIL")

    if not business_email:
        raise ValueError("BUSINESS_EMAIL is missing.")

    subject = (
        f"New {lead['lead_temperature']} Lead - "
        f"{lead['customer_name']}"
    )

    body = f"""
Hello Nexora AI Business Owner,

A new customer enquiry has been received!

CUSTOMER DETAILS
-------------------------
Name: {lead['customer_name']}
Email: {lead['email']}
Business: {lead['business_type']}

CUSTOMER ENQUIRY
-------------------------
{lead['enquiry']}

AI ANALYSIS
-------------------------
Intent: {lead['intent']}
Lead Temperature: {lead['lead_temperature']}
Summary: {lead['summary']}

RECOMMENDED REPLY
-------------------------
{lead['recommended_reply']}

FOLLOW-UP DETAILS
-------------------------
Follow-up Date: {lead['follow_up_date']}
Lead Status: {lead['status']}

Lead ID: {lead['lead_id']}

Regards,
Nexora AI Automation System
"""

    return send_email(business_email, subject, body)


def send_followup_reminder(lead):

    business_email = os.getenv("BUSINESS_EMAIL")

    if not business_email:
        raise ValueError("BUSINESS_EMAIL is missing.")

    subject = f"Follow-up Reminder: {lead['customer_name']}"

    body = f"""
Hello Nexora AI Business Owner,

This is a reminder to follow up with a potential customer.

Customer Name: {lead['customer_name']}
Customer Email: {lead['email']}
Business Type: {lead['business_type']}

Enquiry:
{lead['enquiry']}

AI Lead Temperature: {lead['lead_temperature']}

AI Summary:
{lead['summary']}

Recommended Reply:
{lead['recommended_reply']}

Please contact this customer.

Regards,
Nexora AI Automation
"""

    return send_email(business_email, subject, body)


def send_customer_followup(lead):

    subject = "Following up on your enquiry"

    body = f"""
Hello {lead['customer_name']},

Thank you for contacting us.

We are following up on your recent enquiry about:

{lead['enquiry']}

We would be happy to discuss your requirements
and help you with the next steps.

Please reply to this email if you are still interested.

Best regards,
Nexora AI Team
"""

    return send_email(lead['email'], subject, body)
