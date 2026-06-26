from fastapi import APIRouter, UploadFile, File, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from database import get_db
from models.lead import Lead
from utils.csv_parser import parse_csv
from pipeline import run_pipeline
from agents.email_agent import generate_email

router = APIRouter()


@router.post("/upload")
async def upload_csv(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    contents = await file.read()
    leads_data = parse_csv(contents)

    # Filter out empty rows
    leads_data = [l for l in leads_data if l.get("company_name", "").strip()]

    # Deduplicate — skip if company + email already exists
    created = []
    for lead_data in leads_data:
        exists = db.query(Lead).filter(
            Lead.company_name == lead_data["company_name"],
            Lead.contact_email == lead_data["contact_email"]
        ).first()

        if exists:
            print(f"Skipping duplicate: {lead_data['company_name']}")
            continue

        lead = Lead(**lead_data)
        db.add(lead)
        db.commit()
        db.refresh(lead)
        created.append(lead.id)
        background_tasks.add_task(process_lead, lead.id)

    return {
        "message": f"{len(created)} leads uploaded, {len(leads_data) - len(created)} duplicates skipped",
        "lead_ids": created
    }


def process_lead(lead_id: int):
    from database import SessionLocal
    db = SessionLocal()
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        return

    try:
        result = run_pipeline({
            "company_name": lead.company_name,
            "industry": lead.industry,
            "website": lead.website,
            "contact_name": lead.contact_name,
            "contact_title": lead.contact_title,
            "contact_email": lead.contact_email,
            "manual_signal": lead.manual_signal or ""
        })

        # Save research
        lead.research_summary = result["research"]

        # Save extracted buyer info if CSV was missing it
        extracted_lead = result.get("lead", {})
        if extracted_lead.get("contact_name") and not lead.contact_name:
            lead.contact_name = extracted_lead["contact_name"]
        if extracted_lead.get("contact_title") and not lead.contact_title:
            lead.contact_title = extracted_lead["contact_title"]
        if extracted_lead.get("contact_email") and (not lead.contact_email or "example" in lead.contact_email or "fake" in lead.contact_email):
            lead.contact_email = extracted_lead["contact_email"]

        # Save opportunity fields
        opp = result.get("opportunity", {})
        lead.signal_heat = opp.get("signal_heat", "WATCH")
        lead.signal_type = opp.get("signal_type", "NONE")
        lead.qualification_status = opp.get("qualification_status", "NURTURE")
        lead.qualification_notes = opp.get("qualification_notes", "")
        lead.opportunity = opp.get("opportunity", "")
        lead.opportunity_reasoning = opp.get("reasoning", "")
        lead.business_outcome = opp.get("business_outcome", "")
        lead.suggested_pilot = opp.get("suggested_pilot", "")
        lead.target_stakeholder = opp.get("target_stakeholder", "")

        # Save email sequence
        email = result.get("email", {})
        lead.email_touch1_subject = email.get("touch1_subject", "")
        lead.email_touch1_body = email.get("touch1_body", "")
        lead.email_touch2_subject = email.get("touch2_subject", "")
        lead.email_touch2_body = email.get("touch2_body", "")
        lead.email_touch3_subject = email.get("touch3_subject", "")
        lead.email_touch3_body = email.get("touch3_body", "")
        lead.email_touch4_subject = email.get("touch4_subject", "")
        lead.email_touch4_body = email.get("touch4_body", "")

        # Auto-set approval status based on signal heat
        if lead.signal_heat in ["WATCH", "PASS"]:
            lead.approval_status = lead.signal_heat.lower()
        else:
            lead.approval_status = "pending"

        db.commit()

    except Exception as e:
        print(f"Pipeline error for lead {lead_id}: {e}")
        db.rollback()
    finally:
        db.close()


@router.get("/leads")
def get_leads(db: Session = Depends(get_db)):
    leads = db.query(Lead).order_by(Lead.created_at.desc()).all()
    return leads


@router.get("/leads/{lead_id}")
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    return lead
