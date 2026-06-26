from agents.research_agent import research_company
from agents.opportunity_agent import identify_opportunity
from agents.email_agent import generate_email


def run_pipeline(lead: dict) -> dict:
    """
    Takes a lead dict from CSV.
    Runs 3-agent pipeline: Research → Opportunity → Email.
    Returns result dict.
    """
    company = lead.get("company_name", "")
    website = lead.get("website", "")
    industry = lead.get("industry", "")
    contact_name = lead.get("contact_name", "")
    contact_title = lead.get("contact_title", "")
    contact_email = lead.get("contact_email", "")
    manual_signal = lead.get("manual_signal", "")

    print(f"Processing: {company}")

    # Step 1: Research
    research_summary = research_company(company, website, industry, manual_signal)

    # Step 2: Opportunity
    opp = identify_opportunity(research_summary, industry)

    # Extract buyer info (may be updated by opportunity agent)
    buyer_name = opp.get("buyer_name", "NONE")
    buyer_title = opp.get("buyer_title", "NONE")
    buyer_email = opp.get("buyer_email", "NONE")

    # Fallback to CSV data if opportunity agent didn't find a buyer
    if not buyer_name or buyer_name == "NONE":
        buyer_name = contact_name
    if not buyer_title or buyer_title == "NONE":
        buyer_title = contact_title
    if not buyer_email or buyer_email == "NONE":
        buyer_email = contact_email

    # Step 3: Email
    email_content = generate_email(
        company_name=company,
        contact_name=buyer_name,
        contact_title=buyer_title,
        research_summary=research_summary,
        opportunity=opp,
    )

    return {
        "research": research_summary,
        "opportunity": opp,
        "email": email_content,
        "lead": {
            "contact_name": buyer_name,
            "contact_title": buyer_title,
            "contact_email": buyer_email,
        },
        "signal_heat": opp.get("signal_heat", "WATCH"),
        "signal_type": opp.get("signal_type", "NONE"),
    }
