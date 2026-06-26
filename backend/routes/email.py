from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.lead import Lead
from fastapi.responses import StreamingResponse
from utils.excel_export import export_to_excel
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os
import io

router = APIRouter()

@router.post("/leads/{lead_id}/send")
def send_email(lead_id: int, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()

    if lead.approval_status != "approved":
        return {"error": "Lead not approved yet"}

    msg = MIMEMultipart()
    msg["From"] = os.getenv("SMTP_EMAIL")
    msg["To"] = lead.contact_email
    msg["Subject"] = lead.email_touch1_subject
    msg.attach(MIMEText(lead.email_touch1_body, "plain"))

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(
                os.getenv("SMTP_EMAIL"),
                os.getenv("SMTP_PASSWORD")
            )
            server.send_message(msg)

        lead.send_status = "sent"
        lead.sent_at = datetime.utcnow()
        db.commit()
        return {"message": "Email sent!"}

    except Exception as e:
        return {"error": str(e)}

@router.get("/export")
def export_excel(db: Session = Depends(get_db)):
    leads = db.query(Lead).all()
    excel_bytes = export_to_excel(leads)
    return StreamingResponse(
        io.BytesIO(excel_bytes),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=xarka_leads.xlsx"}
    )
