from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from database import Base


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)

    # From CSV
    company_name = Column(String)
    industry = Column(String)
    website = Column(String)
    contact_name = Column(String)
    contact_title = Column(String)
    contact_email = Column(String)
    manual_signal = Column(String, nullable=True)

    # Research output
    research_summary = Column(Text, nullable=True)

    # Opportunity output
    signal_heat = Column(String, nullable=True)
    signal_type = Column(String, nullable=True)
    qualification_status = Column(String, nullable=True)
    qualification_notes = Column(Text, nullable=True)
    opportunity = Column(String, nullable=True)
    opportunity_reasoning = Column(Text, nullable=True)
    business_outcome = Column(Text, nullable=True)
    suggested_pilot = Column(String, nullable=True)
    target_stakeholder = Column(String, nullable=True)

    # Agent 3 output — 4-touch email sequence
    email_touch1_subject = Column(String, nullable=True)
    email_touch1_body = Column(Text, nullable=True)
    email_touch2_subject = Column(String, nullable=True)
    email_touch2_body = Column(Text, nullable=True)
    email_touch3_subject = Column(String, nullable=True)
    email_touch3_body = Column(Text, nullable=True)
    email_touch4_subject = Column(String, nullable=True)
    email_touch4_body = Column(Text, nullable=True)

    # Status tracking
    approval_status = Column(String, default="pending")   # pending, approved, rejected
    send_status = Column(String, default="not_sent")      # not_sent, sent, bounced
    reply_status = Column(String, default="no_reply")     # no_reply, replied
    meeting_status = Column(String, default="none")       # none, booked

    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now())
    sent_at = Column(DateTime, nullable=True)
