import json
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from webdriver_manager.chrome import ChromeDriverManager

GAF_URL = "https://www.gaf.com/en-us/roofing-contractors/residential?distance=25"

# Maps substrings from li.certification-card__certification text → tier slug
CERT_TIER_MAP = [
    ("president", "presidents_club"),
    ("master elite", "master_elite"),
    ("certified plus", "certified_plus"),
    ("certified", "certified"),
]

SPECIALTY_KEYWORDS = ["metal", "solar", "fortified"]


def _make_driver(headless: bool = False) -> webdriver.Chrome:
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1400,900")
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=options)


def _parse_city_line(text: str) -> tuple[str | None, str | None, float | None]:
    """Parse 'City, ST - X.X mi' into (city, state, distance_miles)."""
    city, state, distance = None, None, None
    # Split on ' - ' to separate location from distance
    if " - " in text:
        loc_part, dist_part = text.split(" - ", 1)
        m = re.search(r"([\d.]+)\s*mi", dist_part)
        if m:
            distance = float(m.group(1))
    else:
        loc_part = text

    # Parse "City, ST"
    m = re.match(r"^(.+),\s*([A-Z]{2})\s*$", loc_part.strip())
    if m:
        city = m.group(1).strip()
        state = m.group(2).strip()

    return city, state, distance


def _parse_cert_tier(card) -> str | None:
    try:
        items = card.find_elements(By.CSS_SELECTOR, "li.certification-card__certification")
        for item in items:
            text = item.text.lower()
            for keyword, tier in CERT_TIER_MAP:
                if keyword in text:
                    return tier
    except Exception:
        pass
    return None


def _parse_specialties(card) -> list:
    found = []
    try:
        # Specialties appear as badge icons; check img alts and card text
        imgs = card.find_elements(By.TAG_NAME, "img")
        img_alts = " ".join((i.get_attribute("alt") or "").lower() for i in imgs)
        text = card.text.lower() + " " + img_alts
        for kw in SPECIALTY_KEYWORDS:
            if kw in text:
                found.append(kw)
    except Exception:
        pass
    return found


def _parse_phone(card) -> str | None:
    try:
        el = card.find_element(By.CSS_SELECTOR, "a.certification-card__phone")
        href = el.get_attribute("href") or ""
        if href.startswith("tel:"):
            return href[4:].strip()
        return el.text.strip() or None
    except NoSuchElementException:
        pass
    return None


def _parse_rating(card) -> float | None:
    try:
        el = card.find_element(By.CSS_SELECTOR, "span.rating-stars__average")
        return float(el.text.strip())
    except (NoSuchElementException, ValueError):
        pass
    return None


def _parse_review_count(card) -> int | None:
    try:
        el = card.find_element(By.CSS_SELECTOR, "span.rating-stars__total")
        m = re.search(r"\((\d+)\)", el.text)
        return int(m.group(1)) if m else None
    except (NoSuchElementException, AttributeError):
        pass
    return None


def _parse_profile_url(card) -> str | None:
    try:
        el = card.find_element(By.CSS_SELECTOR, "h2.certification-card__heading a")
        return el.get_attribute("href") or None
    except NoSuchElementException:
        pass
    return None


def _extract_card(card) -> dict:
    name = None
    try:
        el = card.find_element(By.CSS_SELECTOR, "h2.certification-card__heading a span")
        name = el.text.strip() or None
    except NoSuchElementException:
        pass

    city, state, distance = None, None, None
    try:
        el = card.find_element(By.CSS_SELECTOR, "p.certification-card__city")
        city, state, distance = _parse_city_line(el.text.strip())
    except NoSuchElementException:
        pass

    return {
        "name": name,
        "phone": _parse_phone(card),
        "address": None,  # GAF cards only show city-level location
        "city": city,
        "state": state,
        "zip": None,
        "distance_miles": distance,
        "rating": _parse_rating(card),
        "review_count": _parse_review_count(card),
        "certification_tier": _parse_cert_tier(card),
        "specialties": json.dumps(_parse_specialties(card)),
        "gaf_profile_url": _parse_profile_url(card),
    }


def _get_cards(driver) -> list:
    return driver.find_elements(By.CSS_SELECTOR, "article.certification-card")


def _get_next_page_btn(driver, current_page: int):
    """Return the button for the next page, or None if on the last page."""
    try:
        return driver.find_element(
            By.CSS_SELECTOR,
            f"button.pagination__page[value='{current_page + 1}']"
        )
    except NoSuchElementException:
        return None


def scrape_contractors(headless: bool = False) -> list[dict]:
    driver = _make_driver(headless=headless)
    wait = WebDriverWait(driver, 20)
    contractors = []
    seen_urls = set()

    try:
        driver.get(GAF_URL)

        # Wait for contractor cards to render
        wait.until(lambda d: len(_get_cards(d)) > 0)

        current_page = 1
        while True:
            cards = _get_cards(driver)
            new_count = 0
            for card in cards:
                try:
                    data = _extract_card(card)
                    key = data.get("gaf_profile_url") or data.get("name")
                    if key and key not in seen_urls:
                        seen_urls.add(key)
                        contractors.append(data)
                        new_count += 1
                except Exception as e:
                    print(f"  [skip] card parse error: {e}")

            print(f"Scraped {len(contractors)} contractors so far (page {current_page})...")

            next_btn = _get_next_page_btn(driver, current_page)
            if next_btn is None:
                break

            driver.execute_script("arguments[0].scrollIntoView(true);", next_btn)
            next_btn.click()
            current_page += 1

            # Wait for new cards to load
            try:
                wait.until(EC.staleness_of(cards[0]))
                wait.until(lambda d: len(_get_cards(d)) > 0)
            except TimeoutException:
                break

    finally:
        driver.quit()

    return contractors
