import sys
import os
import json
import time
import argparse

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dotenv import load_dotenv
import openai

from backend.database.db import get_session
from backend.database.models import Contractor, ContractorResearch

load_dotenv()

SYSTEM_PROMPT = """You are a B2B sales intelligence analyst for a roofing materials distributor.
You have been given detailed research on a roofing contractor. Your job is to write a punchy,
actionable sales brief and recommend specific GAF products that match their business.
Always respond with valid JSON. Be specific — reference real details from the research."""

USER_PROMPT_TEMPLATE = """Based on this contractor research, generate a sales brief and product recommendations.

=== CONTRACTOR DATA ===
{context}

Return a JSON object with exactly these 2 fields:
{{
  "sales_brief": "<exactly 4 sentences: (1) who they are and their GAF standing, (2) what makes them a strong lead right now, (3) the specific pitch angle for this call, (4) one concrete next step to suggest>",
  "recommended_products": ["<GAF product 1>", "<GAF product 2>", "<GAF product 3>"]
}}

For recommended_products, choose only from real GAF lines that match their work type:
- Steep-slope residential: Timberline HDZ, Timberline CS, Camelot II, Grand Sequoia AS, StainGuard Plus
- Underlayment/accessories: Deck-Armor, WeatherWatch, StormGuard, ProStart Starter Strip, Seal-A-Ridge
- Ventilation: Cobra Ridge Vent, Master Flow ventilation
- Commercial/flat: EverGuard TPO, EverGuard Extreme TPO

The sales_brief must be specific to this company — reference their certification tier, city,
years in business, owner name, review count, or employees. Do not write generic sentences.
"""


def build_context(c: Contractor, r: ContractorResearch) -> str:
    parts = []
    parts.append(f"Company: {c.name}")
    parts.append(f"Location: {c.city}, {c.state}")
    parts.append(f"GAF Certification: {c.certification_tier}")
    parts.append(f"Rating: {c.rating}/5.0 ({c.review_count or 0} customer reviews)")

    if c.years_in_business:
        parts.append(f"Years in Business: {c.years_in_business}")
    if c.phone:
        parts.append(f"Phone: {c.phone}")
    if c.company_website:
        parts.append(f"Website: {c.company_website}")

    if r.owner_name:
        parts.append(f"Owner: {r.owner_name}")
    if r.employees_estimate:
        parts.append(f"Employees: {r.employees_estimate}")
    if r.bbb_rating:
        parts.append(f"BBB Rating: {r.bbb_rating}{' (Accredited)' if r.bbb_accredited else ''}")
    if r.priority_score:
        parts.append(f"Priority Score: {r.priority_score}/10")

    if r.company_description:
        parts.append(f"\nAbout:\n{r.company_description[:600]}")

    if r.recent_news:
        parts.append(f"\nRecent Activity:\n{r.recent_news[:600]}")

    if r.talking_points:
        try:
            tps = json.loads(r.talking_points)
            if tps:
                parts.append("\nAlready-identified talking points:")
                for tp in tps[:3]:
                    parts.append(f"  - {str(tp)[:200]}")
        except Exception:
            pass

    return "\n".join(parts)


def synthesize(client: openai.OpenAI, c: Contractor, r: ContractorResearch) -> dict:
    context = build_context(c, r)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_PROMPT_TEMPLATE.format(context=context)},
        ],
        temperature=0.3,
        max_tokens=600,
    )
    return json.loads(response.choices[0].message.content)


def run_synthesis(limit: int = None, dry_run: bool = False):
    load_dotenv()
    client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    session = get_session()

    q = (
        session.query(Contractor, ContractorResearch)
        .join(ContractorResearch, Contractor.id == ContractorResearch.contractor_id)
        .filter(ContractorResearch.sales_brief == None)
    )
    if limit:
        q = q.limit(limit)
    rows = q.all()

    print(f"Processing {len(rows)} contractors with research but no sales brief...")

    for i, (c, r) in enumerate(rows):
        print(f"[{i+1}/{len(rows)}] {c.name} ({c.city}, {c.state}) ...", end=" ", flush=True)
        try:
            result = synthesize(client, c, r)
            if not dry_run:
                r.sales_brief = result.get("sales_brief")
                r.recommended_products = json.dumps(result.get("recommended_products", []))
                session.commit()
            print(f"OK")
        except Exception as e:
            session.rollback()
            print(f"ERROR: {e}")
        time.sleep(0.5)

    session.close()
    print("Done.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate OpenAI sales briefs for enriched contractors")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    run_synthesis(limit=args.limit, dry_run=args.dry_run)
