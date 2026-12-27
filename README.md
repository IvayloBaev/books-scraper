# Books to Scrape – Web Scraper to Excel

A Python scraper that collects the full catalogue of [books.toscrape.com](https://books.toscrape.com/) (a public practice site built for scraping) and saves it as a clean CSV file and a formatted Excel report.

![Excel output](images/excel_preview.png)

## What it does

- Goes through every catalogue page by following the **Next** button, so it does not depend on a fixed page count
- Opens each book's page to collect extra details
- Cleans the data: prices as numbers, star ratings as 1–5, stock as a quantity
- Handles missing data (books without a description, out-of-stock items)
- Retries failed requests up to 3 times and waits between requests to avoid overloading the site
- Saves a CSV file and a formatted Excel file

## Output

1,000 books with 8 fields each:

| Field | Example |
|---|---|
| Book name | A Light in the Attic |
| Category | Poetry |
| Price (£) | 51.77 |
| Rating out of 5 | 3 |
| Quantity left | 22 |
| Availability | In stock |
| Description | Full book description |
| Book Url | Clickable "View book" link |

The Excel file includes a styled header row, frozen headers, filters on every column, adjusted column widths, price formatting and clickable links.

## How to run

1. Install Python 3.10 or newer
2. Install the required libraries:
   ```
   pip install -r requirements.txt
   ```
3. Run the scraper:
   ```
   python main.py
   ```
4. When it finishes, `result.csv` and `result.xlsx` appear in the project folder.

A full run takes about 17–20 minutes, because the scraper pauses 1 second between requests.

## Settings

All settings are at the top of `main.py`:

| Setting | What it controls |
|---|---|
| `DELAY` | Pause between requests in seconds |
| `OUTPUT_NAME` | Name of the output files |
| `COLUMNS` | Column names in the output |
| `COLUMN_WIDTHS` | Column widths in the Excel file |

## Built with

- Python
- requests
- BeautifulSoup
- pandas
- openpyxl