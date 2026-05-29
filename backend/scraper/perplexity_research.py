import os
import re
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import requests
from dotenv import load_dotenv

load_dotenv()

PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY")
API_URL = "https://api.perplexity.ai/chat/completions"
MODEL = "sonar-deep-research"
WORKERS = 4
MAX_RETRIES = 4


def research_contractor(name: str, city: str, state: str, website: str = None, phone: str = None) -> dict:
    company_line = f"{name}, based in {city}, {state}"
    if website:
        company_line += f" (website: {website})"
    if phone:
        company_line += f", phone: {phone}"

    prompt = f"""Research this roofing contractor and return a detailed JSON object with everything you can find:

Company: {company_line}

Return a JSON object (can be inside a ```json block) with these fields (use null if not found):
{{
  "owner_name": "full name of owner or principal",
  "years_in_business": <integer>,
  "founded_year": <integer>,
  "company_description": "detailed description of the company",
  "specialties": ["list of services they offer"],
  "service_areas": ["list of cities/counties they serve"],
  "certifications": ["all certifications beyond GAF"],
  "recent_news": "any recent news, awards, expansions, or notable projects",
  "bbb_rating": "BBB rating if found",
  "bbb_accredited": true/false/null,
  "employees_estimate": "rough employee count or size",
  "revenue_estimate": "estimated annual revenue if available",
  "talking_points": ["3-5 specific conversation starters for a sales rep calling about GAF products"],
  "best_time_to_call": "morning/afternoon/any",
  "priority_score": <1-10>,
  "priority_reasoning": "why this score"
}}"""

    headers = {
        "Authorization": f"Bearer {PERPLEXITY_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "You are a B2B sales research assistant. Research companies thoroughly."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.1,
    }

    for attempt in range(MAX_RETRIES):
        response = requests.post(API_URL, headers=headers, json=payload, timeout=300)
        if response.status_code == 429:
            wait = 2 ** attempt * 10  # 10s, 20s, 40s, 80s
            print(f"  429 rate limit, retrying in {wait}s...")
            time.sleep(wait)
            continue
        response.raise_for_status()
        break

    raw = response.json()["choices"][0]["message"]["content"].strip()

    json_match = re.search(r"```json\s*([\s\S]*?)```", raw)
    if json_match:
        try:
            return json.loads(json_match.group(1).strip())
        except json.JSONDecodeError:
            pass

    if raw.startswith("{"):
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            pass

    return {"raw": raw}


def _process_one(contractor_row):
    """Called in thread. Returns (contractor, result_dict) or raises."""
    c_id, name, city, state, website, phone = contractor_row
    result = research_contractor(name, city or "", state or "", website, phone)
    return c_id, name, result


def enrich_all(limit: int = None):
    sys.path.insert(0, ".")
    from backend.database.db import get_session
    from backend.database.models import ContractorResearch

    session = get_session()

    # Raw SQL so we don't need to import Contractor model in threads
    from sqlalchemy import text
    rows = session.execute(text(
        """SELECT c.id, c.name, c.city, c.state, c.company_website, c.phone
           FROM contractors c
           LEFT JOIN contractor_research r ON r.contractor_id = c.id
           WHERE r.id IS NULL"""
    )).fetchall()

    if limit:
        rows = rows[:limit]

    session.close()
    print(f"Researching {len(rows)} contractors with {WORKERS} parallel workers...\n")

    def save(c_id, result):
        s = get_session()
        try:
            row = ContractorResearch(
                contractor_id=c_id,
                researched_at=datetime.now(timezone.utc),
                model=MODEL,
                owner_name=result.get("owner_name"),
                founded_year=result.get("founded_year"),
                company_description=result.get("company_description"),
                specialties=json.dumps(result["specialties"]) if isinstance(result.get("specialties"), list) else result.get("specialties"),
                service_areas=json.dumps(result["service_areas"]) if isinstance(result.get("service_areas"), list) else result.get("service_areas"),
                certifications=json.dumps(result["certifications"]) if isinstance(result.get("certifications"), list) else result.get("certifications"),
                recent_news=result.get("recent_news"),
                bbb_rating=result.get("bbb_rating"),
                bbb_accredited=result.get("bbb_accredited"),
                employees_estimate=result.get("employees_estimate"),
                revenue_estimate=result.get("revenue_estimate"),
                talking_points=json.dumps(result["talking_points"]) if isinstance(result.get("talking_points"), list) else result.get("talking_points"),
                best_time_to_call=result.get("best_time_to_call"),
                priority_score=result.get("priority_score"),
                priority_reasoning=result.get("priority_reasoning"),
            )
            s.add(row)
            s.commit()
        except Exception as e:
            s.rollback()
            print(f"  DB error for contractor {c_id}: {e}")
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=WORKERS) as executor:
        futures = {executor.submit(_process_one, row): row for row in rows}
        done = 0
        for future in as_completed(futures):
            done += 1
            try:
                c_id, name, result = future.result()
                if "raw" in result:
                    print(f"[{done}/{len(rows)}] {name} — WARNING: raw text returned, skipping save")
                else:
                    save(c_id, result)
                    print(f"[{done}/{len(rows)}] {name} — score: {result.get('priority_score')} | {result.get('best_time_to_call')} | owner: {result.get('owner_name')}")
            except Exception as e:
                row = futures[future]
                print(f"[{done}/{len(rows)}] {row[1]} — ERROR: {e}")

    print("\nDone.")


if __name__ == "__main__":
    limit = None
    for arg in sys.argv[1:]:
        if arg.startswith("--limit="):
            limit = int(arg.split("=")[1])

    if "--test" in sys.argv:
        sys.path.insert(0, ".")
        from backend.database.db import get_session
        session = get_session()
        from sqlalchemy import text
        row = session.execute(text("SELECT id, name, city, state, company_website, phone FROM contractors LIMIT 1")).fetchone()
        session.close()
        print(f"Testing: {row[1]} | {row[2]}, {row[3]}")
        result = research_contractor(row[1], row[2] or "", row[3] or "", row[4], row[5])
        print(json.dumps(result, indent=2))
    else:
        enrich_all(limit=limit)
