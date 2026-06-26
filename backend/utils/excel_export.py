import pandas as pd
import io

def export_to_excel(leads: list) -> bytes:
    rows = []
    for lead in leads:
        rows.append({
            "Company": lead.company_name,
            "Industry": lead.industry,
            "Contact": lead.contact_name,
            "Title": lead.contact_title,
            "Email": lead.contact_email,
            "Opportunity": lead.opportunity,
            "Email Subject": lead.email_subject,
            "Approval Status": lead.approval_status,
            "Send Status": lead.send_status,
            "Reply Status": lead.reply_status,
            "Meeting Status": lead.meeting_status,
            "Notes": lead.notes
        })
    df = pd.DataFrame(rows)
    output = io.BytesIO()
    df.to_excel(output, index=False, sheet_name="Leads")
    output.seek(0)
    return output.read()