
from datetime import date

from backend.supabase_client import supabase
from backend.email_notifier import (
    send_followup_reminder,
    send_customer_followup
)


def run_followups(dry_run=True):

    today = date.today().isoformat()

    print(f"Checking follow-ups due on or before {today}")

    # Execution report
    report = {
        "success": True,
        "dry_run": dry_run,
        "date": today,
        "total_due_leads": 0,
        "eligible_leads": 0,
        "owner_reminders_would_send": 0,
        "customer_followups_would_send": 0,
        "owner_reminders_sent": 0,
        "customer_followups_sent": 0,
        "failed_emails": 0,
        "skipped_closed": 0,
        "skipped_customer_followups": 0,
        "message": ""
    }

    # Fetch due leads from Supabase
    response = (
        supabase.table("leads")
        .select("*")
        .lte("follow_up_date", today)
        .execute()
    )

    leads = response.data or []

    report["total_due_leads"] = len(leads)

    if not leads:
        report["message"] = "No leads are due for follow-up."
        print(report["message"])
        return report

    print(f"Found {len(leads)} due lead(s).")

    for lead in leads:

        lead_id = lead.get("lead_id")
        customer_name = lead.get("customer_name", "Unknown")

        status = (lead.get("status") or "").lower()

        if status in ["completed", "converted", "closed"]:
            print(f"Skipping closed lead: {customer_name}")
            report["skipped_closed"] += 1
            continue

        report["eligible_leads"] += 1

        owner_sent = (
            lead.get("owner_reminder_sent") or "No"
        ).lower()

        customer_sent = (
            lead.get("customer_followup_sent") or "No"
        ).lower()

        customer_replied = (
            lead.get("customer_replied") or "No"
        ).lower()

        customer_opted_out = (
            lead.get("customer_opted_out") or "No"
        ).lower()

        # DRY RUN: No emails are sent
        if dry_run:

            print(f"\n[DRY RUN] {customer_name}")

            if owner_sent != "yes":
                print("Would send business-owner reminder.")
                report["owner_reminders_would_send"] += 1

            if (
                customer_sent != "yes"
                and customer_replied != "yes"
                and customer_opted_out != "yes"
            ):
                print("Would send customer follow-up.")
                report["customer_followups_would_send"] += 1

            else:
                report["skipped_customer_followups"] += 1

            continue

        # Send business-owner reminder
        if owner_sent != "yes":

            try:
                send_followup_reminder(lead)

                supabase.table("leads").update({
                    "owner_reminder_sent": "Yes"
                }).eq("lead_id", lead_id).execute()

                report["owner_reminders_sent"] += 1
                print(f"Owner reminder sent: {customer_name}")

            except Exception as error:
                report["failed_emails"] += 1
                print(
                    f"Owner reminder failed for "
                    f"{customer_name}: {error}"
                )

        # Send customer follow-up only when permitted
        if (
            customer_sent != "yes"
            and customer_replied != "yes"
            and customer_opted_out != "yes"
        ):

            try:
                send_customer_followup(lead)

                supabase.table("leads").update({
                    "customer_followup_sent": "Yes"
                }).eq("lead_id", lead_id).execute()

                report["customer_followups_sent"] += 1
                print(f"Customer follow-up sent: {customer_name}")

            except Exception as error:
                report["failed_emails"] += 1
                print(
                    f"Customer follow-up failed for "
                    f"{customer_name}: {error}"
                )

        else:
            report["skipped_customer_followups"] += 1

    report["message"] = "Follow-up processing completed."

    print("\nFollow-up processing completed.")

    return report


if __name__ == "__main__":
    result = run_followups(dry_run=True)
    print(result)
