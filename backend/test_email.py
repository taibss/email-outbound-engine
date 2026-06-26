from agents.email_agent import generate_email

research = """
Company Summary: Orion Mall Panvel is a large retail mall in Navi Mumbai.
Business Type: Shopping Mall
Estimated Scale: $7M revenue, large footprint
Locations: Panvel, Navi Mumbai
Recent Developments: Magnolia Bakery opened 7th Indian outlet here
Operational Signals: Active leasing, strong occupancy growth
Technology Signals: No explicit technology initiatives reported.
"""

opportunity = {
    "opportunity": "Leasing Intelligence with Footfall Analytics",
    "reasoning": "No tech initiatives, strong leasing activity",
    "business_outcome": "10-15% increase in average lease value within 12 months",
    "suggested_pilot": "Deploy sensors in 3 high traffic zones for 3 months",
    "target_stakeholder": "Centre Director"
}

result = generate_email(
    company_name="Orion Mall",
    contact_name="John Smith",
    contact_title="Centre Director",
    research_summary=research,
    opportunity=opportunity
)

print("\n--- SUBJECT ---")
print(result["subject"])
print("\n--- EMAIL BODY ---")
print(result["body"])
