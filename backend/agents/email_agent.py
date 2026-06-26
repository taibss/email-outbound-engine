from openai import OpenAI
from dotenv import load_dotenv
import os
import re

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

SEQUENCES = {
    "MALL": """
4-TOUCH EMAIL SEQUENCE FOR MALL / RETAIL MALL CLIENTS:

Touch 1 — Day 0 (Signal-led opener):
Subject: who walks into [mall name], and what it is worth
Open on the specific trigger (new wing, launch, leasing momentum, new tenant).
Reference the footfall visibility gap — they know revenue per sq ft but not who walks in, where they go, how long they stay.
Pitch: footfall + dwell analytics, tenant performance dashboard, mall app that turns visits into data and data into revenue.
Close: worth 30 minutes?
Sign off: Nayan / Xarka · AI Solutions & Infrastructure

Touch 2 — Day 3 (Energy angle):
Subject: the bill that runs whether anyone shows up
Open by connecting footfall to energy — the same sensors that count visitors also tune HVAC in real time.
Footfall on the revenue side, energy on the cost side — both tracked from the same infrastructure.
Pitch: smart parking, personalized promotions, energy optimization as biggest controllable cost in a mall.
Close: schedule a quick call — cal.com link
Sign off: Nayan / Xarka · AI Solutions & Infrastructure

Touch 3 — Day 8 (Scoped project):
Subject: start with one property
Offer a scoped project on a single mall: footfall + dwell analytics + tenant performance dashboard.
If it earns its place, extend to the full portfolio.
Fixed scope, fixed cost, weeks not months.
Sign off: Nayan / Xarka · AI Solutions & Infrastructure

Touch 4 — Day 14 (Breakup):
Subject: parking this for now
Pause the thread. The single-property offer stands whenever timing is right.
Wish them well. No pressure.
Sign off: Nayan / Xarka · AI Solutions & Infrastructure
""",
    "HVAC": """
4-TOUCH EMAIL SEQUENCE FOR HVAC / BUILDING SERVICES CLIENTS:

Touch 1 — Day 0 (Signal-led opener):
Subject: the energy you cannot see at [company]
Open on the specific trigger (new connected products, AMC growth, expansion, new facility).
Reference: energy waste invisible without sensors, reactive breakdowns vs scheduled service.
Pitch: IoT remote monitoring + predictive maintenance on one building or fleet.
Close: worth 30 minutes?
Sign off: Nayan / Xarka · AI Solutions & Infrastructure

Touch 2 — Day 3 (Proof):
Subject: from breakdowns to a schedule
Show proof: failures stop being surprises, field team plans its week instead of firefighting.
AMC customer portal scales the relationship — clients self-serve, your team focuses on growth.
Pitch: predictive maintenance turns reactive service into scheduled efficiency.
Close: schedule a quick call — cal.com link
Sign off: Nayan / Xarka · AI Solutions & Infrastructure

Touch 3 — Day 8 (Scoped pilot):
Subject: a scoped pilot for [company]
Offer a fixed-cost pilot on one site or fleet: monitoring + predictive maintenance + dashboard.
Fixed scope, fixed cost, delivered in weeks not months.
Sign off: Nayan / Xarka · AI Solutions & Infrastructure

Touch 4 — Day 14 (Breakup):
Subject: last note
Leave it here. The pilot offer stands whenever timing is right.
Wish them well with their expansion or launch.
Sign off: Nayan / Xarka · AI Solutions & Infrastructure
""",
    "MANUFACTURING": """
4-TOUCH EMAIL SEQUENCE FOR MANUFACTURING CLIENTS:

Touch 1 — Day 0 (Signal-led opener):
Subject: the data your machines already have
Open on the specific trigger (new plant, PLI investment, data/IoT hiring, expansion).
Reference: machines generating data that never reaches managers in time.
Pitch: predictive maintenance + vision quality inspection + OEE dashboards wired to existing ERP.
Start with one line or critical assets.
Close: worth 30 minutes?
Sign off: Nayan / Xarka · AI Solutions & Infrastructure

Touch 2 — Day 3 (Proof):
Subject: downtime you schedule instead of suffer
Show proof: system flags failing asset days in advance, output recovered from assets you already own.
No new hardware. No factory shutdown. Just data wired to decisions.
Pitch: predictive maintenance turns unplanned downtime into scheduled maintenance windows.
Close: schedule a quick call — cal.com link
Sign off: Nayan / Xarka · AI Solutions & Infrastructure

Touch 3 — Day 8 (Scoped pilot):
Subject: one line, fixed scope
Offer a fixed-cost pilot on one line or critical assets: predictive maintenance + OEE dashboard + integration with existing systems.
Fixed scope, fixed cost, weeks not months.
Sign off: Nayan / Xarka · AI Solutions & Infrastructure

Touch 4 — Day 14 (Breakup):
Subject: closing this out
Stop here. The single-line pilot is ready whenever priority shifts.
Wish them well with their ramp or new plant.
Sign off: Nayan / Xarka · AI Solutions & Infrastructure
"""
}


def generate_email(
    company_name: str,
    contact_name: str,
    contact_title: str,
    research_summary: str,
    opportunity: dict
) -> dict:

    signal_heat = opportunity.get("signal_heat", "WATCH")

    if signal_heat in ["WATCH", "PASS"]:
        return {
            "touch1_subject": "", "touch1_body": "",
            "touch2_subject": "", "touch2_body": "",
            "touch3_subject": "", "touch3_body": "",
            "touch4_subject": "", "touch4_body": "",
            "note": f"Email not generated — signal heat is {signal_heat}. {opportunity.get('qualification_notes', '')}"
        }

    # Determine vertical from opportunity or research
    opp_text = opportunity.get("opportunity", "").upper()
    research_upper = research_summary.upper()[:300]

    vertical = None
    for key in SEQUENCES:
        if key in opp_text or key in research_upper:
            vertical = key
            break

    if not vertical:
        vertical = "HVAC"

    sequence = SEQUENCES[vertical]

    signal_type = opportunity.get("signal_type", "recent developments")
    suggested_pilot = opportunity.get("suggested_pilot", "")
    reasoning = opportunity.get("reasoning", "")
    business_outcome = opportunity.get("business_outcome", "")
    qualification_notes = opportunity.get("qualification_notes", "")

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b:free",
        messages=[
            {
                "role": "system",
                "content": f"""You are writing a 4-touch B2B email outreach sequence for Nayan Tripathi at Xarka AI Technologies.

Each touch builds on the previous one. The sequence runs over 14 days.
Every email must feel personal — written for THIS company, not a template.

SEQUENCE STRUCTURE:
{sequence}

STRICT RULES:
- 150-250 words per touch
- Do NOT use: AI, machine learning, artificial intelligence, smart, innovative, cutting-edge, leveraging, synergy
- Do NOT start with: I hope, Hope this finds you, My name is
- Do NOT say "I came across your company"
- Reference something SPECIFIC from the research (a number, a project, a recent event)
- Sound like it was written for this one company, not a template
- Each touch has one ask only — a 30-minute call
- Sign off every touch as: Nayan / Xarka · AI Solutions & Infrastructure

For Touch 2, include: cal.com link for scheduling.
For Touch 3, make the pilot concrete and scoped.
For Touch 4, keep it short — a graceful close, no pressure.

Respond in EXACTLY this format with no markdown:
Touch 1 Subject: [subject]
Touch 1 Body: [body]
Touch 2 Subject: [subject]
Touch 2 Body: [body]
Touch 3 Subject: [subject]
Touch 3 Body: [body]
Touch 4 Subject: [subject]
Touch 4 Body: [body]"""
            },
            {
                "role": "user",
                "content": f"""Write the 4-touch email sequence:

Company: {company_name}
Contact: {contact_name}, {contact_title}

Buy Signal Detected: {signal_type}
Signal Heat: {signal_heat}
Vertical: {vertical}

Research findings:
{research_summary}

Opportunity:
{opportunity.get('opportunity', '')}

Reasoning:
{reasoning}

Business outcome:
{business_outcome}

Suggested pilot:
{suggested_pilot}

Qualification notes:
{qualification_notes}"""
            }
        ]
    )

    raw = response.choices[0].message.content
    print("RAW EMAIL SEQUENCE OUTPUT:\n", raw)

    result = {
        "touch1_subject": "", "touch1_body": "",
        "touch2_subject": "", "touch2_body": "",
        "touch3_subject": "", "touch3_body": "",
        "touch4_subject": "", "touch4_body": "",
    }

    touches = re.split(r'\n(?=Touch \d Subject:)', raw.strip())
    for touch in touches:
        touch = touch.strip()
        subject_match = re.search(r'Touch (\d) Subject:\s*(.*)', touch)
        body_match = re.search(r'Touch \d Body:\s*(.*)', touch, re.DOTALL)
        if subject_match and body_match:
            n = subject_match.group(1)
            result[f"touch{n}_subject"] = subject_match.group(2).strip()
            result[f"touch{n}_body"] = body_match.group(1).strip()

    return result
