from openai import OpenAI
from dotenv import load_dotenv
import os
import re
import json

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

# Full capability framework from the Signal Playbook
XARKA_CAPABILITIES = """
HVAC (OEMs, contractors, EPCs, BMS integrators, facility management firms):
- Predictive maintenance (flag failures before they happen)
- Energy optimization (cut 15-25% of energy waste)
- IoT remote monitoring (real-time equipment visibility)
- Field service app (technician dispatch, replace phone calls and spreadsheets)
- AMC customer portal (self-service for clients)
- BMS dashboards (building management visibility)
Land project: Remote monitoring + predictive maintenance pilot on one building/fleet
Retainer: ₹4L/month as the standing AI pod
Buyers: Head of Operations, Head of Service, Energy Manager, CTO, Founder

RETAIL MALLS (mall operators, developers, large retail chains, asset managers):
- Footfall and dwell analytics (who walks in, where they go, dwell time)
- Loyalty and mall app (visits into data, data into revenue)
- Smart parking (occupancy, guidance, revenue)
- Tenant performance dashboard (which stores drive traffic, which underperform)
- Energy and HVAC optimization (biggest controllable cost in a mall)
- Personalized promotions (targeted offers based on shopper behaviour)
Land project: Footfall + dwell analytics on one mall, or the mall loyalty app
Retainer: ₹4L/month, energy optimization as natural expansion
Buyers: Mall Director, CEO, VP Operations, Head of Marketing, Head of Facilities, CFO

MANUFACTURING (mid to large manufacturers, multi-plant operators, OEMs):
Industries: auto components, pharma, FMCG, chemicals, electronics, heavy engineering
Clusters: Pune, Gujarat, Tamil Nadu, NCR
- Predictive maintenance (eliminate unplanned downtime on critical assets)
- Computer vision quality inspection (replace manual inspection, reduce rejects)
- OEE and production dashboards (live output, downtime, efficiency)
- Energy optimization (15-25% of energy lost to inefficient machine operation)
- ERP/MES integration (data trapped in machines reaches managers in real time)
- Worker safety vision (detect unsafe behaviour on factory floor)
Land project: Predictive maintenance pilot on one line, or vision quality inspection cell
Retainer: ₹4L/month, expand to plant-wide and add quality/energy layers
Buyers: Plant Head, COO, VP Operations, Head of Maintenance, Head of Digital/Industry 4.0, IT Director

NOT A FIT (do not generate email):
- Pure software/IT companies (they build this themselves)
- Early-stage startups (cannot afford ₹10L project floor)
- Companies with fewer than ₹100Cr revenue and no funding (too small)
- Online-only retailers with no physical footprint
- Professional services (law, consulting, finance) with no operations/manufacturing
"""

# Qualification checks from playbook Section 05
QUALIFICATION_CHECKS = """
Check 01 - Size: ₹100Cr+ revenue, OR well-funded, OR multi-site/multi-plant, OR Grade A mall
Check 02 - Timing: A hot or warm buy signal exists
Check 03 - Power: Named buyer who can approve ₹10L without a 6-month committee (COO, Plant Head, Mall Director, CDO, founder)
Check 04 - Pain: Measurable pain (downtime hours, energy bill, footfall numbers, quality reject rate)
Check 05 - No entrenched incumbent already doing this exact job
"""

# Signal heat definitions
SIGNAL_HEAT = """
HOT (act within 72 hours):
- New senior digital/tech hire in last 6 months (CDO, CIO, Head of Digital, VP IT, Head of Industry 4.0)
- New plant, mall, or major capex announced
- Actively hiring for data/AI/IoT/automation roles
- RFP or tender open for digital/AI/automation work
- ERP/cloud/MES migration underway

WARM (act within 1-2 weeks):
- Leadership talking publicly about digital/AI/smart buildings
- ESG or net-zero commitment made
- New MD/CEO/COO with transformation mandate
- Competitor just announced AI/digital deployment
- Weak digital footprint at a company that can clearly afford better

WATCH (nurture, do not pitch yet):
- Right industry, right size, but no live trigger found
- Attending relevant events but no company trigger

PASS (no email, not a fit):
- Wrong industry for Xarka
- Too small to fund ₹10L project
- No reachable buyer
- Entrenched incumbent already doing this
"""


def identify_opportunity(research_summary: str, industry: str) -> dict:

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b:free",
        messages=[
            {
                "role": "system",
                "content": f"""You are a senior business development analyst for Xarka AI Technologies.

Xarka ships the working AI layer: dashboards, models, apps, IoT monitoring, the implementation layer.
Pricing floor: ₹10L project to land, ₹4L/month retainer to expand.
A company that cannot absorb ~₹50L/year is not a lead.

Your job:
1. Read the research and buy signals
2. Run the qualification checks
3. Score the signal heat
4. If Hot or Warm: identify the best Xarka opportunity
5. If Watch: note why and what signal to wait for
6. If Pass: explain why it's not a fit

XARKA CAPABILITIES:
{XARKA_CAPABILITIES}

QUALIFICATION CHECKS:
{QUALIFICATION_CHECKS}

SIGNAL HEAT DEFINITIONS:
{SIGNAL_HEAT}

Respond in EXACTLY this JSON format, nothing else:
{{
  "signal_heat": "HOT|WARM|WATCH|PASS",
  "signal_type": "brief description of the specific signal found, or NONE",
  "qualification_status": "GO|NURTURE|PASS",
  "qualification_notes": "which checks passed or failed",
  "opportunity": "the single best Xarka offering for this company, or NOT_A_FIT",
  "reasoning": "why this opportunity, tied to the specific signals and research found",
  "business_outcome": "specific measurable outcome Xarka would deliver",
  "suggested_pilot": "concrete first project scoped to one site/line/building",
  "target_stakeholder": "specific named person or title who approves ₹10L",
  "buyer_name": "full name of the best person to contact, extracted from research. If not found, write NONE",
  "buyer_title": "their exact title, extracted from research. If not found, write NONE",
  "buyer_email": "their email address if found in research, otherwise write NONE"
}}"""
            },
            {
                "role": "user",
                "content": f"""Industry: {industry}

Company Research + Buy Signals:
{research_summary}

Analyze this company and return the JSON."""
            }
        ]
    )

    raw = response.choices[0].message.content
    print("RAW OPPORTUNITY OUTPUT:\n", raw)

    # Default result
    result = {
        "signal_heat": "WATCH",
        "signal_type": "NONE",
        "qualification_status": "NURTURE",
        "qualification_notes": "",
        "opportunity": "",
        "reasoning": "",
        "business_outcome": "",
        "suggested_pilot": "",
        "target_stakeholder": "",
        "buyer_name": "NONE",
        "buyer_title": "NONE",
        "buyer_email": "NONE"
    }

    try:
        # Strip markdown fences if present
        clean = re.sub(r'```json|```', '', raw).strip()
        parsed = json.loads(clean)
        result.update(parsed)
    except Exception as e:
        print(f"JSON parse error: {e}")
        # Fallback: try to extract signal_heat at minimum
        if "HOT" in raw:
            result["signal_heat"] = "HOT"
        elif "WARM" in raw:
            result["signal_heat"] = "WARM"
        elif "PASS" in raw:
            result["signal_heat"] = "PASS"
        result["reasoning"] = raw

    print("SIGNAL HEAT RESULT:", result.get("signal_heat"))
    print("QUALIFICATION STATUS:", result.get("qualification_status"))
    print("RAW LLM OUTPUT:", raw)

    return result
