from agents.sourcing_agent import source_leads

leads = source_leads(
    industry="Mall",
    location="India",
    count=5
)

print(f"\n===== FOUND {len(leads)} LEADS =====\n")
for lead in leads:
    print(f"Company: {lead['company_name']}")
    print(f"Contact: {lead['contact_name']} — {lead['contact_title']}")
    print(f"Email: {lead['contact_email']}")
    print(f"Employees: {lead.get('employees', 'unknown')}")
    print(f"Funding: {lead.get('funding', 'none')}")
    print(f"ICP Score: {lead.get('icp_score', 'not scored')}/10")
    print(f"Reason: {lead.get('icp_reason', '')}")
    print("---")