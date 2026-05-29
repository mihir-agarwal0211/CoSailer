import json
import re
import time
from datetime import datetime, timezone
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from webdriver_manager.chrome import ChromeDriverManager


def _make_driver(headless: bool = False) -> webdriver.Chrome:
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1400,900")
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=options)


def _text(driver, css, default=None):
    try:
        return driver.find_element(By.CSS_SELECTOR, css).text.strip() or default
    except NoSuchElementException:
        return default


def _attr(driver, css, attribute, default=None):
    try:
        return driver.find_element(By.CSS_SELECTOR, css).get_attribute(attribute) or default
    except NoSuchElementException:
        return default


def _parse_address(raw: str) -> dict:
    """Parse '1998 Hillside Ave, New Hyde Park NY, 11040 USA' into parts."""
    result = {"address": None, "city": None, "state": None, "zip": None}
    if not raw:
        return result
    raw = raw.replace(" USA", "").strip()
    # Match: street, City ST, ZIP
    m = re.match(r"^(.+),\s*(.+?)\s+([A-Z]{2}),\s*(\d{5}(?:-\d{4})?)$", raw)
    if m:
        result["address"] = m.group(1).strip()
        result["city"] = m.group(2).strip()
        result["state"] = m.group(3).strip()
        result["zip"] = m.group(4).strip()
    else:
        result["address"] = raw
    return result


def _parse_years_in_business(driver) -> int | None:
    try:
        details = driver.find_elements(By.CSS_SELECTOR, "div.contractor-details__info")
        for block in details:
            title = block.find_element(By.CSS_SELECTOR, "h3.contractor-details__title").text.strip()
            if "years in business" in title.lower():
                desc = block.find_element(By.CSS_SELECTOR, "p.contractor-details__description").text.strip()
                m = re.search(r"(\d{4})", desc)
                if m:
                    return datetime.now().year - int(m.group(1))
    except (NoSuchElementException, Exception):
        pass
    return None


def _parse_contractor_id(driver) -> str | None:
    try:
        el = driver.find_element(By.CSS_SELECTOR, "[data-contractor-id]")
        return el.get_attribute("data-contractor-id")
    except NoSuchElementException:
        pass
    # Fallback: parse from URL
    url = driver.current_url
    m = re.search(r"-(\d+)$", url.rstrip("/"))
    return m.group(1) if m else None


def _parse_reviews(driver) -> list[dict]:
    reviews = []
    try:
        quotes = driver.find_elements(By.CSS_SELECTOR, "p.contractor-reviews__quote-text")
        cites = driver.find_elements(By.CSS_SELECTOR, "cite.contractor-reviews__cite")
        for i, quote in enumerate(quotes):
            entry = {"text": quote.text.strip()}
            if i < len(cites):
                cite_text = cites[i].text.strip()
                parts = [p.strip() for p in cite_text.split("\n") if p.strip()]
                entry["author"] = parts[0] if parts else None
                entry["date"] = parts[1] if len(parts) > 1 else None
            reviews.append(entry)
    except Exception:
        pass
    return reviews


def scrape_profile(driver, url: str) -> dict:
    wait = WebDriverWait(driver, 15)
    driver.get(url)

    try:
        wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "address.image-masthead-carousel__address")
        ))
    except TimeoutException:
        pass

    # Reviews load via Swiper JS — wait separately
    try:
        wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "p.contractor-reviews__quote-text")
        ))
    except TimeoutException:
        pass

    # Address
    raw_address = _text(driver, "address.image-masthead-carousel__address")
    addr = _parse_address(raw_address)

    # Website
    website = _attr(driver, "a[data-layer*='visit website click']", "href")

    # About
    about_parts = driver.find_elements(By.CSS_SELECTOR, "div.about-us-block__description p")
    about = "\n\n".join(p.text.strip() for p in about_parts if p.text.strip()) or None

    # Contractor ID
    contractor_id = _parse_contractor_id(driver)

    # Years in business
    years = _parse_years_in_business(driver)

    # Reviews
    reviews = _parse_reviews(driver)

    return {
        "address": addr["address"],
        "city": addr["city"] or None,
        "state": addr["state"] or None,
        "zip": addr["zip"],
        "company_website": website,
        "company_description": about,
        "contractor_id": contractor_id,
        "years_in_business": years,
        "reviews": json.dumps(reviews) if reviews else None,
        "enriched_at": datetime.now(timezone.utc),
    }


def enrich_all(headless: bool = False, limit: int = None):
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    from backend.database.db import get_session
    from backend.database.models import Contractor

    session = get_session()
    q = session.query(Contractor).filter(Contractor.enriched_at == None)
    if limit:
        q = q.limit(limit)
    contractors = q.all()
    print(f"Enriching {len(contractors)} contractors...")

    driver = _make_driver(headless=headless)
    try:
        for i, c in enumerate(contractors):
            print(f"[{i+1}/{len(contractors)}] {c.name} ...")
            try:
                data = scrape_profile(driver, c.gaf_profile_url)
                for key, val in data.items():
                    setattr(c, key, val)
                session.commit()
                print(f"  OK — {data.get('address')}, {data.get('zip')} | site: {data.get('company_website')}")
            except Exception as e:
                session.rollback()
                print(f"  ERROR: {e}")
            time.sleep(1)
    finally:
        driver.quit()
        session.close()

    print("Done.")


if __name__ == "__main__":
    import sys
    headless = "--headless" in sys.argv
    limit = None
    for arg in sys.argv:
        if arg.startswith("--limit="):
            limit = int(arg.split("=")[1])
    enrich_all(headless=headless, limit=limit)
