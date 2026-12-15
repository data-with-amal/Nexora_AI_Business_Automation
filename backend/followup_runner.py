
import csv
import os
import tempfile

from datetime import date
from pathlib import Path

from backend.email_notifier import (
    send_followup_reminder,
    send_customer_followup
)


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
LEADS_FILE = BASE_DIR / "data" / "leads.csv"


def run_followups():

    if not LEADS_FILE.exists():
        print("No leads.csv file found.")
        return

    with open(LEADS_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        fieldnames = list(reader.fieldnames or [])
        leads = list(reader)

    if not fieldnames:
        print("The CSV file has no headers.")
        return

    # Support older CSV files
    for field in [
        "owner_reminder_sent",
        "customer_followup_sent",
        "customer_replied",
        "customer_opted_out"
    ]:
        if field not in fieldnames:
            fieldnames.append(field)

    today = date.today()
    updated = False

    for lead in leads:

        lead.setdefault("owner_reminder_sent", "No")
        lead.setdefault("customer_followup_sent", "No")
        lead.setdefault("customer_replied", "No")
        lead.setdefault("customer_opted_out", "No")

        followup_date = lead.get("follow_up_date", "").strip()

        if not followup_date:
            continue

        try:
            due_date = date.fromisoformat(followup_date)
        except ValueError:
            print(
                f"Invalid follow-up date for "
                f"{lead.get('customer_name', 'unknown')}"
            )
            continue

        if due_date > today:
            continue

        if lead.get("status", "").lower() in [
            "completed", "converted", "closed"
        ]:
            print(
                f"Skipping closed lead: "
                f"{lead.get('customer_name', 'unknown')}"
            )
            continue

        # Send owner reminder
        if lead["owner_reminder_sent"].lower() != "yes":

            try:
                send_followup_reminder(lead)
                lead["owner_reminder_sent"] = "Yes"
                updated = True
                print(
                    f"Owner reminder sent: "
                    f"{lead['customer_name']}"
                )

            except Exception as error:
                print(f"Owner reminder failed: {error}")

        # Check customer reply and opt-out status
        customer_replied = lead["customer_replied"].lower()
        customer_opted_out = lead["customer_opted_out"].lower()

        # Send customer follow-up only when permitted
        if (
            lead["customer_followup_sent"].lower() != "yes"
            and customer_replied != "yes"
            and customer_opted_out != "yes"
        ):

            try:
                send_customer_followup(lead)
                lead["customer_followup_sent"] = "Yes"
                updated = True
                print(
                    f"Customer follow-up sent: "
                    f"{lead['customer_name']}"
                )

            except Exception as error:
                print(f"Customer follow-up failed: {error}")

    # Save updated tracking information
    if updated:

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                newline="",
                encoding="utf-8",
                delete=False,
                dir=LEADS_FILE.parent,
                suffix=".tmp"
            ) as temp_file:

                temp_path = Path(temp_file.name)

                writer = csv.DictWriter(
                    temp_file,
                    fieldnames=fieldnames,
                    extrasaction="ignore"
                )

                writer.writeheader()
                writer.writerows(leads)

            os.replace(temp_path, LEADS_FILE)

            print("Lead tracking updated successfully.")

        finally:
            if temp_path and temp_path.exists():
                temp_path.unlink()

    else:
        print("No follow-up emails were sent.")


if __name__ == "__main__":
    run_followups()
