# 🕷️ Internshala Python Developer Job Scraper

A Python web scraper that collects job listings from [Internshala](https://internshala.com/jobs/python-developer-jobs) and exports them to CSV and JSON.

## ✨ Features

- Scrapes job title, company, location, salary, posted date, and URL
- Handles **pagination** (configurable number of pages)
- **Random delay** (1–3s) between requests to avoid rate-limiting
- Graceful **error handling** — skips failed pages, uses "N/A" for missing fields
- Exports to both **CSV** and **JSON**
- Console progress updates and a final summary

## 📦 Installation

```bash
# 1. Clone or download the project
# 2. Install dependencies
pip install -r requirements.txt
```

## 🚀 Usage

```bash
python scraper.py
```

The scraper will:
1. Fetch up to 3 pages of results (configurable via `PAGES_TO_SCRAPE` in the script)
2. Parse each job card
3. Save output to `jobs_output.csv` and `jobs_output.json`
4. Print a summary to the console

## 📊 Sample Output

| Title            | Company             | Location       | Salary                   | Posted Date  |
|------------------|---------------------|----------------|--------------------------|--------------|
| Python Developer | Stage X             | Bhopal         | ₹ 2,00,000 - 4,00,000   | 3 weeks ago  |
| Python Developer | Your Digital Lift   | Thane, Mumbai  | ₹ 3,00,000 - 5,00,000   | 2 days ago   |
| Python Developer | Voicedots Infotech  | Work from home | ₹ 2,00,000 - 2,40,000   | 1 week ago   |

## 📚 Libraries Used

| Library          | Purpose                                                |
|------------------|--------------------------------------------------------|
| `requests`       | Send HTTP requests to fetch web pages                  |
| `beautifulsoup4` | Parse HTML and extract data from the page DOM          |
| `lxml`           | Fast HTML/XML parser backend used by BeautifulSoup     |
| `pandas`         | Structure, clean, and export data as CSV/JSON          |
| `time` / `random`| Built-in — add random delays between requests          |
| `json`           | Built-in — serialize data to JSON format               |
| `datetime`       | Built-in — timestamp the scraping run                  |

## ⚙️ Configuration

Open `scraper.py` and edit the constants at the top:

```python
BASE_URL = "https://internshala.com/jobs/python-developer-jobs"
PAGES_TO_SCRAPE = 3
CSV_OUTPUT = "jobs_output.csv"
JSON_OUTPUT = "jobs_output.json"
```

## 📝 License

This project is for **educational purposes only**. Always respect a website's `robots.txt` and terms of service when scraping.
