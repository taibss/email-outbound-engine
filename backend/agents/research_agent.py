from duckduckgo_search import DDGS
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

# Universal queries — run for every lead regardless of channel
UNIVERSAL_QUERIES = [
    "{company} CDO chief digital officer appointed joined",
    "{company} CIO chief information officer hired new role",
    "{company} head of digital transformation joined",
    "{company} VP IT industry 4.0 hired new leadership",
    "{company} new plant announcement greenfield 2024 2025 2026",
    "{company} factory expansion capacity investment announcement",
    "{company} new mall launch opening Grade A 2024 2025 2026",
    "{company} capex investment announcement India",
    "{company} funding raised capital series investment",
    "{company} hiring data engineer IoT ML automation",
    "{company} hiring digital transformation roles",
    "{company} careers data scientist machine learning engineer",
    "{company} RFP tender digital automation AI",
    "{company} tender procurement IT systems automation",
    "{company} RFQ request for proposal technology digital",
    "{company} SAP S4HANA migration implementation",
    "{company} ERP rollout implementation go-live",
    "{company} MES manufacturing execution system implementation",
    "{company} cloud migration AWS Azure digital infrastructure",
    "{company} CEO interview digital transformation AI strategy",
    "{company} leadership speech Industry 4.0 smart manufacturing",
    "{company} conference talk smart building AI IoT",
    "{company} podcast interview technology strategy",
    "{company} ESG commitment net zero sustainability",
    "{company} energy efficiency ECBC compliance green building",
    "{company} carbon neutrality target sustainability report",
    "{company} green certification IGBC GRIHA LEED",
    "{company} annual report sustainability energy",
    "{company} new managing director CEO appointed 2024 2025 2026",
    "{company} leadership change CEO COO new appointment",
    "{company} hiring digital transformation",
    "{company} AI IoT automation investment",
    "{company} revenue annual report 2024 2025",
    "{company} revenue crore financial results",
    "{company} employees headcount organization size",
]

CHANNEL_QUERIES = {
    "HVAC": [
        "{company} connected products IoT HVAC launch",
        "{company} AMC annual maintenance contract growth",
        "{company} BMS building management system upgrade",
        "{company} energy audit HVAC optimization",
        "{company} field service digital technician dispatch",
        "{company} ECBC energy conservation building code compliance",
    ],
    "MALL": [
        "{company} mall footfall analytics digital",
        "{company} mall loyalty program app launch",
        "{company} smart parking occupancy guidance",
        "{company} tenant performance retail analytics",
        "{company} mall energy optimization HVAC",
        "{company} CBRE ANAROCK mall pipeline",
    ],
    "MANUFACTURING": [
        "{company} unplanned downtime maintenance issue",
        "{company} OEE overall equipment effectiveness improvement",
        "{company} quality reject recall manufacturing",
        "{company} PLI production linked incentive investment",
        "{company} predictive maintenance manufacturing plant",
        "{company} computer vision quality inspection",
        "{company} worker safety automation manufacturing",
    ],
}

CHANNEL_MAP = {
    "HVAC": "HVAC",
    "RETAIL": "MALL",
    "MALL": "MALL",
    "MANUFACTURING": "MANUFACTURING",
    "FACTORY": "MANUFACTURING",
    "INDUSTRIAL": "MANUFACTURING",
}

def detect_channel(industry: str, company_name: str = "", research: str = "") -> str:
    upper = (industry + " " + company_name + " " + research).upper()
    for key, channel in CHANNEL_MAP.items():
        if key in upper:
            return channel
    return None

def get_signal_queries(company_name: str, industry: str) -> list:
    queries = list(UNIVERSAL_QUERIES)
    channel = detect_channel(industry, company_name)
    if channel and channel in CHANNEL_QUERIES:
        queries.extend(CHANNEL_QUERIES[channel])
    return queries

def ddg_search(query: str, max_results: int = 3) -> list:
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            return [{"title": r.get("title", ""), "content": r.get("body", ""), "url": r.get("href", "")} for r in results]
    except Exception as e:
        print(f"DDG search error for '{query}': {e}")
        return []

def research_company(company_name: str, website: str, industry: str, manual_signal: str = "") -> str:

    # Step 1: General company research
    general_results = ddg_search(f"{company_name} {industry} company operations news India", max_results=5)

    # Step 2: Signal-specific searches (the radar)
    queries = get_signal_queries(company_name, industry)
    channel = detect_channel(industry, company_name)
    print(f"Radar: {len(queries)} queries for channel={channel}")
    signal_results = []
    for query_template in queries:
        query = query_template.replace("{company}", company_name)
        results = ddg_search(query, max_results=2)
        for r in results:
            signal_results.append({
                "signal_query": query,
                "title": r["title"],
                "content": r["content"][:300],
                "url": r["url"]
            })

    # Step 3: Combine everything
    raw_data = f"""
GENERAL SEARCH RESULTS:
{general_results}

SIGNAL RADAR RESULTS:
{signal_results}
"""

    # Step 4: LLM summarizes + extracts signals
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b:free",
        messages=[
            {
                "role": "system",
                "content": """You are a business research analyst preparing a brief for a B2B sales team.

Summarize the company into 300-500 words AND extract any buy signals found.

IMPORTANT: If a Manual Signal is provided by Rajat, treat it as a CONFIRMED HOT or WARM signal — do not question it. It overrides the radar.

Buy signals to look for:
- New senior digital/tech hire (CDO, CIO, Head of Digital, VP IT, Head of Industry 4.0)
- New plant, mall, site, or major capex announced
- Actively hiring for data, AI, IoT, automation roles
- Open RFP or tender for digital/AI/automation work
- ERP, cloud, or MES migration underway
- ESG or net-zero commitment made publicly
- New MD, CEO, or COO with transformation mandate
- Competitor just announced AI/digital deployment
- Weak digital footprint at a company that can afford better
- Leadership talking publicly about digital/AI/smart buildings

Format your output EXACTLY like this (no markdown, no bold):

Company Summary:
[summary here]

Business Type:
[type here]

Estimated Scale:
[scale here]

Locations:
[locations here]

Recent Developments:
[developments here]

Operational Signals:
[operational signals here]

Technology Signals:
[technology signals here]

Buy Signals Detected:
[List each signal found as: SIGNAL_TYPE | evidence | source. If none found, write NONE.
If a Manual Signal was provided, prepend it as the FIRST entry: MANUAL_SIGNAL | {manual_signal} | provided by Rajat]"""
            },
            {
                "role": "user",
                "content": f"""Research this company:
Company: {company_name}
Industry: {industry}
Website: {website}
Manual Signal from Rajat: {manual_signal if manual_signal else 'None provided'}

Raw data:
{raw_data}"""
            }
        ]
    )

    return response.choices[0].message.content
