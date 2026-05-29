import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from backend.scraper.gaf_scraper import scrape_contractors
from backend.database.db import init_db, get_session
from backend.database.models import Contractor

if __name__ == "__main__":
    headless = "--headless" in sys.argv

    print("Initializing database...")
    init_db()

    print(f"Starting scrape (headless={headless})...")
    data = scrape_contractors(headless=headless)

    session = get_session()
    try:
        for row in data:
            contractor = Contractor(**row)
            session.add(contractor)
        session.commit()
        print(f"Seeded {len(data)} contractors into DB")
    except Exception as e:
        session.rollback()
        print(f"DB error: {e}")
        raise
    finally:
        session.close()
