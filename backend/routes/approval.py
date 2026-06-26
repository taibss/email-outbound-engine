from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.lead import Lead
from pydantic import BaseModel
from typing import Optional

router = APIRouter()


class ApprovalUpdate(BaseModel):
    approval_status: str
    email_touch1_subject: Optional[str] = None
    email_touch1_body: Optional[str] = None
    email_touch2_subject: Optional[str] = None
    email_touch2_body: Optional[str] = None
    email_touch3_subject: Optional[str] = None
    email_touch3_body: Optional[str] = None
    email_touch4_subject: Optional[str] = None
    email_touch4_body: Optional[str] = None
    notes: Optional[str] = None
    opportunity: Optional[str] = None
    opportunity_reasoning: Optional[str] = None
    suggested_pilot: Optional[str] = None


@router.put("/leads/{lead_id}/approve")
def update_approval(
    lead_id: int,
    update: ApprovalUpdate,
    db: Session = Depends(get_db)
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    lead.approval_status = update.approval_status
    if update.email_touch1_subject is not None:
        lead.email_touch1_subject = update.email_touch1_subject
    if update.email_touch1_body is not None:
        lead.email_touch1_body = update.email_touch1_body
    if update.email_touch2_subject is not None:
        lead.email_touch2_subject = update.email_touch2_subject
    if update.email_touch2_body is not None:
        lead.email_touch2_body = update.email_touch2_body
    if update.email_touch3_subject is not None:
        lead.email_touch3_subject = update.email_touch3_subject
    if update.email_touch3_body is not None:
        lead.email_touch3_body = update.email_touch3_body
    if update.email_touch4_subject is not None:
        lead.email_touch4_subject = update.email_touch4_subject
    if update.email_touch4_body is not None:
        lead.email_touch4_body = update.email_touch4_body
    if update.notes is not None:
        lead.notes = update.notes
    if update.opportunity is not None:
        lead.opportunity = update.opportunity
    if update.opportunity_reasoning is not None:
        lead.opportunity_reasoning = update.opportunity_reasoning
    if update.suggested_pilot is not None:
        lead.suggested_pilot = update.suggested_pilot
    db.commit()
    return {"message": "Updated successfully"}
