# GAF Scraper -- Claude Code Plan

## Goal
Scrape all GAF-certified residential contractors (zip 10013, 25mi radius) using Selenium and store in SQLite.

---

## Files to Create
```
backend/
├── scraper/
│   └── gaf_scraper.py
├── database/
│   ├── models.py
│   └── db.py
└── seed.py
```

---

## Step 1 -- Database (models.py + db.py)

SQLite via SQLAlchemy. Single `contractors` table with these columns:

**From GAF scrape:**
- id, name, phone, address, city, state, zip, distance_miles
- rating (float), review_count (int)
- certification_tier (str): `presidents_club` | `master_elite` | `certified_plus` | `certified`
- specialties (JSON string): e.g. `["metal", "solar", "fortified"]`
- gaf_profile_url

**Enrichment fields (null for now):**
- owner_name, company_website, years_in_business
- company_description, recent_news
- priority_score, priority_reasoning, sales_brief
- talking_points (JSON), recommended_products (JSON), best_time_to_call

**Meta:**
- contacted (bool, default False), enriched_at, created_at

---

## Step 2 -- Selenium Scraper (gaf_scraper.py)

### Setup
- Use `selenium` + `webdriver-manager` for Chrome
- Run headless=False first to debug, headless=True for final run

### Flow
1. Open `https://www.gaf.com/en-us/roofing-contractors/residential`
2. Find zip input field, clear it, type `10013`
3. Find distance dropdown, select `25 miles`
4. Click search button
5. Wait for contractor cards to appear (explicit wait, not sleep)
6. Loop: scrape visible cards → click "Load More" if exists → repeat until no more button
7. Return list of dicts

### For each contractor card, extract:
- **name** -- heading text inside card
- **phone** -- tel: link or phone text
- **address/city/state/zip** -- address block text, parse it
- **distance_miles** -- "X.X miles" text, strip to float
- **rating** -- star rating number
- **review_count** -- "(X reviews)" text, strip to int
- **certification_tier** -- map badge/icon class or alt text:
  - "President's Club" → `presidents_club`
  - "Master Elite" → `master_elite`
  - "Certified Plus" → `certified_plus`
  - "Certified" → `certified`
- **specialties** -- check for metal/solar/fortified badge icons, build list
- **gaf_profile_url** -- href on the card's main link

### Error handling
- Wrap each card extraction in try/except -- skip bad cards, don't crash
- If a field is missing, store None
- Print progress: "Scraped X contractors so far..."

---

## Step 3 -- Seed Script (seed.py)

1. Call `scrape_contractors()` from gaf_scraper.py
2. Get DB session
3. For each contractor dict: create `Contractor` ORM object, add to session
4. Commit, print: `"Seeded X contractors into DB"`

---

## Requirements
```
selenium
webdriver-manager
sqlalchemy
python-dotenv
```

---

## Run Command
```bash
pip install -r requirements.txt
python seed.py
```

---

## Notes for Claude Code
- Inspect the live DOM to find actual CSS selectors -- don't guess
- Use `WebDriverWait` + `expected_conditions` everywhere, no `time.sleep`
- The "Load More" button may be paginated or infinite scroll -- handle both
- certification_tier mapping must be exact strings as listed above
- specialties must always be stored as JSON string `json.dumps([...])`