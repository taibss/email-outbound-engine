import requests
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

APOLLO_API_KEY = os.getenv("APOLLO_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

INDUSTRY_MAP = {
    "Mall": {
        "titles": ["Centre Director", "Mall Manager", "Operations Head", "Leasing Head"],
        "keywords": ["shopping mall", "retail mall", "shopping center"]
    },
    "Retail": {
        "titles": ["Retail Operations Manager", "Regional Manager", "Store Director"],
        "keywords": ["retail", "supermarket", "hypermarket"]
    },
    "Manufacturing": {
        "titles": ["Plant Head", "Operations Director", "Production Manager", "Factory Manager"],
        "keywords": ["manufacturing", "factory", "production plant"]
    },
    "HVAC": {
        "titles": ["Facility Manager", "Operations Manager", "Maintenance Head"],
        "keywords": ["HVAC", "facility management", "building services"]
    }
}

def search_leads(industry: str, location: str = "India", per_page: int = 10) -> list:
    """Search Apollo for leads by industry and location"""

    industry_config = INDUSTRY_MAP.get(industry, {
        "titles": ["Operations Manager"],
        "keywords": [industry]
    })

    print(f"Searching Apollo for {industry} leads in {location}...")

    response = requests.post(
        "https://api.apollo.io/v1/people/search",
        headers={
            "Content-Type": "application/json",
            "Cache-Control": "no-cache",
            "X-Api-Key": APOLLO_API_KEY
        },
        json={
            "person_titles": industry_config["titles"],
            "person_locations": [location],
            "q_keywords": " OR ".join(industry_config["keywords"]),
            "page": 1,
            "per_page": per_page
        }
    )

    if response.status_code != 200:
        print(f"Apollo error: {response.status_code} - {response.text}")
        return []

    data = response.json()
    people = data.get("people", [])

    leads = []
    for person in people:
        org = person.get("organization", {}) or {}
        lead = {
            "company_name": org.get("name", ""),
            "industry": industry,
            "website": org.get("website_url", ""),
            "contact_name": f"{person.get('first_name', '')} {person.get('last_name', '')}".strip(),
            "contact_title": person.get("title", ""),
            "contact_email": person.get("email", ""),
            "linkedin_url": person.get("linkedin_url", ""),
            "funding": org.get("latest_funding_stage", ""),
            "employees": org.get("estimated_num_employees", ""),
            "city": person.get("city", ""),
        }

        # only add if we have minimum required info
        if lead["company_name"] and lead["contact_email"]:
            leads.append(lead)

    print(f"Found {len(leads)} leads")
    return leads


def enrich_lead(lead: dict) -> dict:
    """Use Apollo to enrich a lead with more company data"""

    if not lead.get("contact_email"):
        return lead

    print(f"Enriching {lead['company_name']}...")

    response = requests.post(
        "https://api.apollo.io/v1/people/match",
        headers={
            "Content-Type": "application/json",
            "Cache-Control": "no-cache",
            "X-Api-Key": APOLLO_API_KEY
        },
        json={
            "email": lead["contact_email"],
            "reveal_personal_emails": False
        }
    )

    if response.status_code != 200:
        return lead

    data = response.json()
    person = data.get("person", {}) or {}
    org = person.get("organization", {}) or {}

    # enrich with additional Apollo data
    lead["funding"] = org.get("latest_funding_stage", lead.get("funding", ""))
    lead["employees"] = org.get("estimated_num_employees", lead.get("employees", ""))
    lead["technologies"] = [t.get("name") for t in org.get("technology_names", [])][:5]
    lead["hiring_signals"] = org.get("job_postings_count", 0)
    lead["linkedin_url"] = person.get("linkedin_url", lead.get("linkedin_url", ""))

    return lead


def score_leads(leads: list, industry: str) -> list:
    """Use GPT-OSS to score and rank leads by ICP fit"""

    if not leads:
        return []

    print("Scoring leads with GPT-OSS...")

    leads_text = "\n".join([
        f"{i+1}. {l['company_name']} | {l['contact_title']} | "
        f"Employees: {l.get('employees', 'unknown')} | "
        f"Funding: {l.get('funding', 'none')} | "
        f"Hiring: {l.get('hiring_signals', 0)} open roles | "
        f"Tech: {', '.join(l.get('technologies', []))}"
        for i, l in enumerate(leads)
    ])

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b:free",
        messages=[
            {
                "role": "system",
                "content": f"""You are an ICP (Ideal Customer Profile) scoring agent for Xarka,
                a computer vision and AI analytics company targeting {industry} companies in India.
                
                Score each lead from 1-10 based on:
                - Company size (bigger = better for Xarka)
                - Funding stage (funded companies have budget)
                - Hiring signals (hiring = growing = has budget)
                - Technology adoption (low tech = Xarka opportunity)
                
                Respond ONLY with a JSON array like:
                [{{"rank": 1, "score": 9, "reason": "Large funded company, actively hiring"}}]
                One object per lead in the same order."""
            },
            {
                "role": "user",
                "content": f"Score these {industry} leads for Xarka:\n\n{leads_text}"
            }
        ]
    )

    import json
    import re

    raw = response.choices[0].message.content
    raw = re.sub(r'```json|```', '', raw).strip()

    try:
        scores = json.loads(raw)
        for i, lead in enumerate(leads):
            if i < len(scores):
                lead["icp_score"] = scores[i].get("score", 5)
                lead["icp_reason"] = scores[i].get("reason", "")

        # sort by score highest first
        leads.sort(key=lambda x: x.get("icp_score", 0), reverse=True)

    except Exception as e:
        print(f"Scoring parse error: {e}")

    return leads


def source_leads(industry: str, location: str = "India", count: int = 10) -> list:
    """Full sourcing pipeline — search, enrich, score"""

    # Step 1 — search Apollo
    leads = search_leads(industry, location, count)

    if not leads:
        return []

    # Step 2 — enrich each lead
    enriched = []
    for lead in leads:
        enriched.append(enrich_lead(lead))

    # Step 3 — score and rank with GPT-OSS
    scored = score_leads(enriched, industry)

    return scored