import time
import random
import csv
import os
from datetime import datetime
from playwright.sync_api import sync_playwright

# === CONFIG ===
CSV_FILE = "community_managers.csv"
PROFILE_DIR = "./linkedin_profile"

# Updated keywords for Community Managers and related roles
PEOPLE_KEYWORDS = [
    '"Community Manager"',
    '"Community Lead"',
    '"Community Director"',
    '"Social Media Manager"',
    '"Social Media Specialist"',
    '"Community Engagement Manager"',
    '"Community Growth Manager"',
    '"Community Operations Manager"',
    '"Community Strategy Manager"',
    '"Developer Relations"',
    '"DevRel"',
    '"Community Advocate"',
    '"Community Coordinator"',
    '"Brand Community Manager"',
    '"Online Community Manager"'
]

# CSV Headers
CSV_HEADERS = [
    "Name",
    "Username", 
    "Platform",
    "Bio/Job Title",
    "Community Role",
    "Profile URL",
    "Search Keyword",
    "Date Added",
    "Contacted",
    "Notes"
]

# === CSV SETUP ===
def setup_csv():
    """Initialize CSV file with headers if it doesn't exist, or load existing URLs"""
    existing_urls = set()
    
    if not os.path.exists(CSV_FILE):
        # Create new CSV file with headers
        with open(CSV_FILE, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(CSV_HEADERS)
        print(f"✅ Created new CSV file: {CSV_FILE}")
    else:
        # Load existing URLs to avoid duplicates
        with open(CSV_FILE, 'r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if 'Profile URL' in row and row['Profile URL']:
                    existing_urls.add(row['Profile URL'])
        print(f"✅ Loaded {len(existing_urls)} existing profiles from {CSV_FILE}")
    
    return existing_urls

def save_to_csv(leads):
    """Save leads to CSV file"""
    if not leads:
        return
    
    try:
        with open(CSV_FILE, 'a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerows(leads)
        print(f"    💾 Added {len(leads)} new leads to {CSV_FILE}")
    except Exception as e:
        print(f"    [!] Error writing to CSV: {e}")

# === UTILS ===
def extract_username(profile_url):
    return profile_url.rstrip('/').split('/')[-1]

def prettify_username(username):
    # Convert "sanjoor-prem" -> "Sanjoor Prem"
    parts = username.replace('-', ' ').replace('.', ' ').split()
    return ' '.join(word.capitalize() for word in parts if word)

def try_alternative_search_selectors(page):
    """Try different selectors to find search results"""
    selectors_to_try = [
        'div.qzNyIFAzZJZBwmIgXqVzEZAKEhfUFiMYsI',  # Original selector
        '.reusable-search__result-container',
        '[data-chameleon-result-urn]',
        '.entity-result__item',
        '.search-result__wrapper',
        '.search-results-container .artdeco-entity-lockup',
        '.search-results li',
        '.search-result',
        'div[data-test-search-result]'
    ]
    
    for selector in selectors_to_try:
        cards = page.query_selector_all(selector)
        if cards:
            print(f"    ✅ Found {len(cards)} cards using selector: {selector}")
            return cards
    
    print("    ❌ No cards found with any selector")
    return []
    """Check if the bio contains community management related keywords"""
    if not bio_text:
        return False
    
    bio_lower = bio_text.lower()
    community_indicators = [
        'community', 'social media', 'engagement', 'brand advocate',
        'user experience', 'customer success', 'developer relations',
        'devrel', 'community building', 'social strategy', 'content strategy'
    ]
    
    return any(indicator in bio_lower for indicator in community_indicators)

# === PEOPLE SEARCH (PAGINATED, ROBUST) ===
def scrape_people_search(page, keyword, known_urls, num_pages=10):
    today = datetime.today().strftime('%Y-%m-%d')
    quoted_keyword = keyword

    for page_num in range(1, num_pages + 1):
        print(f"Loading page {page_num} for {quoted_keyword}...")
        query = quoted_keyword.replace(' ', '%20')
        if page_num == 1:
            search_url = f"https://www.linkedin.com/search/results/people/?keywords={query}&origin=GLOBAL_SEARCH_HEADER"
        else:
            search_url = f"https://www.linkedin.com/search/results/people/?keywords={query}&origin=GLOBAL_SEARCH_HEADER&page={page_num}"
        try:
            page.goto(search_url, timeout=60000)
            time.sleep(5)
            
            # Debug: Print page title and URL to verify we're on the right page
            page_title = page.title()
            current_url = page.url
            print(f"    📄 Page title: {page_title}")
            print(f"    🔗 Current URL: {current_url}")
            
        except Exception as e:
            print(f"    [!] Timeout or navigation error on page {page_num} for '{keyword}': {e}")
            continue

def is_community_role(bio_text):
    """Check if the bio contains community management related keywords"""
    if not bio_text:
        return False
    
    bio_lower = bio_text.lower()
    community_indicators = [
        'community', 'social media', 'engagement', 'brand advocate',
        'user experience', 'customer success', 'developer relations',
        'devrel', 'community building', 'social strategy', 'content strategy'
    ]
    
    return any(indicator in bio_lower for indicator in community_indicators)

# === PEOPLE SEARCH (PAGINATED, ROBUST) ===
def scrape_people_search(page, keyword, known_urls, num_pages=10):
    today = datetime.today().strftime('%Y-%m-%d')
    quoted_keyword = keyword

    for page_num in range(1, num_pages + 1):
        print(f"Loading page {page_num} for {quoted_keyword}...")
        query = quoted_keyword.replace(' ', '%20')
        if page_num == 1:
            search_url = f"https://www.linkedin.com/search/results/people/?keywords={query}&origin=GLOBAL_SEARCH_HEADER"
        else:
            search_url = f"https://www.linkedin.com/search/results/people/?keywords={query}&origin=GLOBAL_SEARCH_HEADER&page={page_num}"
        try:
            page.goto(search_url, timeout=60000)
            time.sleep(5)
            
            # Debug: Print page title and URL to verify we're on the right page
            page_title = page.title()
            current_url = page.url
            print(f"    📄 Page title: {page_title}")
            print(f"    🔗 Current URL: {current_url}")
            
        except Exception as e:
            print(f"    [!] Timeout or navigation error on page {page_num} for '{keyword}': {e}")
            continue

        # Try multiple selectors for search result cards
        cards = try_alternative_search_selectors(page)
        
        print(f"  Found {len(cards)} cards on page {page_num} for {quoted_keyword}")
        if not cards:
            print("  No more results, stopping early.")
            break

        page_leads = []
        for card in cards:
            try:
                profile_link_el = card.query_selector('a[href*="/in/"]')
                if not profile_link_el:
                    continue
                profile_url = profile_link_el.get_attribute('href').split('?')[0]
                if profile_url in known_urls:
                    continue

                # === Full Name Logic ===
                # 1. Best: inner <span aria-hidden="true">
                name = ""
                name_span = profile_link_el.query_selector('span[aria-hidden="true"]')
                if name_span and name_span.inner_text().strip():
                    name = name_span.inner_text().strip()
                else:
                    # 2. Next: try .t-16 a
                    t16_a = card.query_selector('.t-16 a')
                    if t16_a and t16_a.inner_text().strip():
                        name = t16_a.inner_text().strip()
                    else:
                        # 3. Fallback: build from profile slug
                        username = extract_username(profile_url)
                        name = prettify_username(username)

                # === OTW/Community Role logic (adapted from your working version) ===
                img_el = card.query_selector('img')
                img_url = img_el.get_attribute('src') if img_el else ""
                # Check for community manager indicators instead of OTW
                has_cm_frame = img_url and '/profile-framedphoto-' in img_url

                # === Bio/Header ===
                header_div = card.query_selector('div.RHIaxMYqSWhVYuOKZGwUdCILPpNyxMAnQ')
                bio_header = (header_div.inner_text() or "").strip() if header_div else ""

                # === Community Role Check ===
                # Mark if this appears to be a community role
                is_cm_role = "Yes" if (is_community_role(bio_header) or 
                                    any(cm_term.lower().replace('"', '') in bio_header.lower() 
                                        for cm_term in ['community manager', 'social media', 'community lead']) or
                                    has_cm_frame) else "Likely"

                lead = [
                    name,
                    extract_username(profile_url),
                    "LinkedIn",
                    bio_header,
                    is_cm_role,  # Community Role column
                    profile_url,
                    keyword,
                    today,
                    "FALSE",
                    ""
                ]
                if name and profile_url:
                    page_leads.append(lead)
                    known_urls.add(profile_url)
                    print(f"    ✅ [People] {name} - {bio_header[:50]}{'...' if len(bio_header) > 50 else ''} ({profile_url})")
                else:
                    print(f"    ⚠️  Skipped profile with missing name or URL: {profile_url}")

                # Sleep a bit after each profile
                time.sleep(random.uniform(0.5, 1.1))
            except Exception as ex:
                print(f"    [!] Error parsing people card: {ex}")

        # --- Save to CSV after each page ---
        if page_leads:
            save_to_csv(page_leads)

        # Human delay before next page
        wait_time = random.uniform(7, 12)
        print(f"    ⏳ Waiting {wait_time:.1f}s before next page...")
        time.sleep(wait_time)

# === MAIN ===
def main():
    print("🚀 Starting LinkedIn Community Manager Scraper")
    print(f"📁 Results will be saved to: {CSV_FILE}")
    
    # Setup CSV and load existing URLs
    existing_urls = setup_csv()
    
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=False,
            args=['--start-maximized']
        )
        page = browser.new_page()
        page.goto("https://www.linkedin.com/")
        print("🛑 Please log in to LinkedIn in the browser, then press ENTER here to continue.")
        input()
        print("✅ Continuing...")

        # PEOPLE SEARCH FOR COMMUNITY MANAGERS
        for keyword in PEOPLE_KEYWORDS:
            print(f"\n🔎 [Community Managers] Searching: {keyword}")
            scrape_people_search(page, keyword, existing_urls, num_pages=10)
            time.sleep(2)

        browser.close()
        print(f"\n🎉 Scraping completed! Check {CSV_FILE} for results.")

if __name__ == '__main__':
    main()