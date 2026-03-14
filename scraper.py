"""
Internshala Python Developer Job Scraper
=========================================
Scrapes job listings from Internshala's Python Developer jobs page,
handles pagination, and exports data to CSV and JSON.

Usage:
    python scraper.py
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import json
from datetime import datetime


# ----------------------------------------------
#  CONFIGURATION
# ----------------------------------------------

BASE_URL = "https://internshala.com/jobs/python-developer-jobs"
PAGES_TO_SCRAPE = 3          # Number of pages to attempt
CSV_OUTPUT = "jobs_output.csv"
JSON_OUTPUT = "jobs_output.json"

# Realistic browser User-Agent to avoid being blocked
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


# ----------------------------------------------
#  FETCH A SINGLE PAGE
# ----------------------------------------------

def get_page(url: str, page: int) -> BeautifulSoup | None:
    """
    Fetch a page of job listings and return a BeautifulSoup object.
    Returns None if the request fails.
    """
    # Build the paginated URL (page 1 has no suffix)
    if page == 1:
        full_url = url
    else:
        full_url = f"{url}/page-{page}"

    print(f"[->] Fetching page {page}: {full_url}")

    try:
        response = requests.get(full_url, headers=HEADERS, timeout=15)
        response.raise_for_status()  # Raise an error for 4xx / 5xx status codes
        print(f"[OK] Page {page} loaded successfully (status {response.status_code})")
        return BeautifulSoup(response.text, "lxml")

    except requests.exceptions.HTTPError as e:
        print(f"[X] HTTP error on page {page}: {e}")
    except requests.exceptions.ConnectionError:
        print(f"[X] Connection error on page {page}. Check your internet.")
    except requests.exceptions.Timeout:
        print(f"[X] Timeout on page {page}. The server took too long.")
    except requests.exceptions.RequestException as e:
        print(f"[X] Unexpected error on page {page}: {e}")

    return None  # Return None so the caller can skip this page


# ----------------------------------------------
#  PARSE JOB CARDS FROM A PAGE
# ----------------------------------------------

def parse_jobs(soup: BeautifulSoup) -> list[dict]:
    """
    Extract individual job listings from a BeautifulSoup page object.
    Returns a list of dictionaries, one per job.
    """
    jobs = []

    # Each job card lives in a div with class 'individual_internship'
    cards = soup.find_all("div", class_="individual_internship")

    if not cards:
        print("    [!] No job cards found on this page.")
        return jobs

    for card in cards:
        job = {}

        # --- Job Title ---
        title_tag = card.find("a", class_="job-title-href")
        job["title"] = title_tag.get_text(strip=True) if title_tag else "N/A"

        # --- Job URL (relative -> absolute) ---
        if title_tag and title_tag.get("href"):
            href = title_tag["href"]
            job["url"] = f"https://internshala.com{href}" if href.startswith("/") else href
        else:
            job["url"] = "N/A"

        # --- Company Name ---
        company_tag = card.find("p", class_="company-name")
        if not company_tag:
            # Fallback: try div.company-name > p
            company_div = card.find("div", class_="company-name")
            company_tag = company_div.find("p") if company_div else None
        job["company"] = company_tag.get_text(strip=True) if company_tag else "N/A"

        # --- Location ---
        # Server HTML: <p class="row-1-item locations"> > <span> > <a>text</a>
        loc_p = card.find("p", class_="locations")
        if loc_p:
            loc_links = loc_p.find_all("a")
            if loc_links:
                locations = [a.get_text(strip=True) for a in loc_links if a.get_text(strip=True)]
                job["location"] = ", ".join(locations) if locations else "N/A"
            else:
                job["location"] = loc_p.get_text(strip=True) or "N/A"
        else:
            job["location"] = "N/A"

        # --- Salary / Stipend ---
        # Server HTML: <span class="desktop"> inside a <div class="row-1-item">
        salary_span = card.find("span", class_="desktop")
        if salary_span:
            job["salary"] = salary_span.get_text(strip=True) or "N/A"
        else:
            # Fallback: try the mobile span
            salary_mobile = card.find("span", class_="mobile")
            job["salary"] = salary_mobile.get_text(strip=True) if salary_mobile else "N/A"

        # --- Posted Date ---
        # Server HTML: <div class="status-inactive"> or <div class="status-info"> > <span>
        date_div = card.find("div", class_="status-inactive") or card.find("div", class_="status-info")
        if date_div:
            date_span = date_div.find("span")
            job["posted_date"] = date_span.get_text(strip=True) if date_span else "N/A"
        else:
            job["posted_date"] = "N/A"

        jobs.append(job)

    print(f"    [OK] Parsed {len(jobs)} job(s) from this page.")
    return jobs


# ----------------------------------------------
#  CLEAN & NORMALIZE DATA
# ----------------------------------------------

def clean_data(jobs: list[dict]) -> list[dict]:
    """
    Strip extra whitespace, fix encoding issues, and replace empty
    values with 'N/A'.
    """
    cleaned = []
    for job in jobs:
        clean_job = {}
        for key, value in job.items():
            if isinstance(value, str):
                # Normalize whitespace and strip
                value = " ".join(value.split())
                # Replace empty strings with N/A
                value = value if value else "N/A"
                # Fix common encoding artifacts
                value = value.replace("\u00a0", " ")   # non-breaking space
                value = value.replace("\u200b", "")    # zero-width space
            clean_job[key] = value
        cleaned.append(clean_job)
    return cleaned


# ----------------------------------------------
#  SAVE DATA TO CSV AND JSON
# ----------------------------------------------

def save_data(df: pd.DataFrame, csv_path: str, json_path: str) -> None:
    """
    Save the DataFrame to both a CSV file and a JSON file.
    """
    # Save as CSV
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    print(f"\n[SAVED] {len(df)} jobs -> {csv_path}")

    # Save as JSON (orient='records' gives a list of objects)
    records = df.to_dict(orient="records")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    print(f"[SAVED] {len(df)} jobs -> {json_path}")


# ----------------------------------------------
#  PRINT SUMMARY
# ----------------------------------------------

def print_summary(df: pd.DataFrame) -> None:
    """
    Print a final summary: total jobs, run timestamp, and a preview
    of the first few rows.
    """
    print("\n" + "=" * 60)
    print("  SCRAPING SUMMARY")
    print("=" * 60)
    print(f"  Total jobs scraped : {len(df)}")
    print(f"  Run completed at   : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  CSV output         : {CSV_OUTPUT}")
    print(f"  JSON output        : {JSON_OUTPUT}")
    print("=" * 60)

    if not df.empty:
        print("\n  Preview (first 5 rows):\n")
        # Encode safely for Windows console (handles non-ASCII like the rupee symbol)
        preview = df.head().to_string(index=False)
        print(preview.encode("ascii", errors="replace").decode("ascii"))
    else:
        print("\n  [!] No jobs were scraped. The site may have changed its structure.")

    print()


# ----------------------------------------------
#  MAIN ENTRY POINT
# ----------------------------------------------

def main():
    """
    Orchestrate the full scraping workflow:
    fetch pages -> parse jobs -> clean data -> save -> summarize.
    """
    print("=" * 60)
    print("  Internshala Python Developer Job Scraper")
    print(f"  Target : {BASE_URL}")
    print(f"  Pages  : {PAGES_TO_SCRAPE}")
    print("=" * 60 + "\n")

    all_jobs = []

    for page_num in range(1, PAGES_TO_SCRAPE + 1):
        # Fetch the page HTML
        soup = get_page(BASE_URL, page_num)

        if soup is None:
            # Page failed — skip it but keep going
            print(f"    [!] Skipping page {page_num} due to fetch error.\n")
            continue

        # Parse job cards from the page
        page_jobs = parse_jobs(soup)
        all_jobs.extend(page_jobs)

        # If no jobs found, we may have run past the last page
        if not page_jobs:
            print(f"    [i] No more results after page {page_num}. Stopping early.\n")
            break

        # Random delay between requests to be respectful to the server
        if page_num < PAGES_TO_SCRAPE:
            delay = random.uniform(1, 3)
            print(f"    ... Waiting {delay:.1f}s before next request...\n")
            time.sleep(delay)

    # ── Post-processing ───────────────────────
    if not all_jobs:
        print("\n[!] No jobs were collected. Nothing to save.")
        return

    # Clean and normalize
    print(f"\n[*] Cleaning {len(all_jobs)} job record(s)...")
    all_jobs = clean_data(all_jobs)

    # Convert to DataFrame
    df = pd.DataFrame(all_jobs)

    # Reorder columns for readability
    column_order = ["title", "company", "location", "salary", "posted_date", "url"]
    df = df[[col for col in column_order if col in df.columns]]

    # Save to files
    save_data(df, CSV_OUTPUT, JSON_OUTPUT)

    # Print summary
    print_summary(df)


# ----------------------------------------------

if __name__ == "__main__":
    main()
