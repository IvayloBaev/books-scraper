from bs4 import BeautifulSoup
import requests
import re
import time
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

DELAY = 1
RATING = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}
BASE_URL = 'https://books.toscrape.com/catalogue/'
COLUMNS = ['Book name', 'Category', 'Price (£)', 'Rating out of 5', 'Quantity left', 'Availability', 'Description',
           'Book Url']
OUTPUT_NAME = 'result'
COLUMN_WIDTHS = {'A': 45, 'B': 20, 'C': 15, 'D': 20, 'E': 20, 'F': 15, 'G': 90, 'H': 14}


def get_soup(url):
    """Download a page and return it as BeautifulSoup. Retries up to 3 times."""
    for attempt in range(1, 4):
        try:
            time.sleep(DELAY)
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, "html.parser")
            return soup
        except requests.RequestException:
            print(f"Attempt {attempt} failed: {url}")
    else:
        raise Exception(f"Could not load {url} after 3 attempts")


def get_books_from_page(url):
    """Collect all books from one catalogue page. Returns the books and whether there is a next page."""
    soup = get_soup(url)
    has_next = True
    next_tag = soup.find('li', attrs={'class': 'next'})
    if next_tag is None:
        has_next = False

    books = soup.find_all('article', attrs={'class': 'product_pod'})

    results = []

    for book in books:
        title_tag = book.find('h3').find('a')
        title = title_tag['title']

        price_tag = book.find('p', attrs={'class': 'price_color'})
        price = float(price_tag.text.replace('£', ''))

        availability_tag = book.find('p', attrs={'class': 'availability'})
        availability = availability_tag.text.strip()

        rating_tag = book.find('p', attrs={'class': 'star-rating'})
        rating = RATING[rating_tag['class'][1]]

        link = BASE_URL + title_tag['href']
        category, stock, description = get_book_information(link)

        results.append((title, category, price, rating, stock, availability, description, link))

    return results, has_next


def get_book_information(url):
    """Open a book's page and return its category, stock and description."""
    soup = get_soup(url)

    breadcrumb_tag = soup.find('ul', attrs={'class': 'breadcrumb'})
    breadcrumb_items = breadcrumb_tag.find_all('li')
    category = breadcrumb_items[2].text.strip()

    availability_tag = soup.find('p', attrs={'class': 'availability'})
    availability = availability_tag.text.strip()
    stock_match = re.search(r'\d+', availability)
    if stock_match is None:
        stock = 0
    else:
        stock = int(stock_match.group())

    description_tag = soup.find('div', attrs={'id': 'product_description'})
    if description_tag is not None:
        description = description_tag.find_next('p').text.replace('...more', '')
    else:
        description = 'No description is available'

    return category, stock, description


def scrape_all_books():
    """Go through all catalogue pages and return every book."""
    n = 1
    has_next = True
    all_books = []

    while has_next:
        print(f"Page {n}")
        url = f"{BASE_URL}page-{n}.html"
        books, has_next = get_books_from_page(url)
        all_books.extend(books)
        n += 1
    print(f"Total books: {len(all_books)}")
    return all_books


def save_to_csv(df):
    """Save the books to a CSV file that opens correctly in Excel."""
    df.to_csv(f"{OUTPUT_NAME}.csv", index=False, encoding="utf-8-sig")


def save_to_xlsx(df):
    """Save the books to a formatted Excel file."""
    df.to_excel(f"{OUTPUT_NAME}.xlsx", index=False)

    wb = load_workbook(f"{OUTPUT_NAME}.xlsx")
    ws = wb.active
    ws.auto_filter.ref = ws.dimensions
    ws.freeze_panes = 'A2'

    for column, width in COLUMN_WIDTHS.items():
        ws.column_dimensions[column].width = width

    # Hyperlink style resets alignment, so it must be applied before alignment
    for cell in ws['H'][1:]:
        cell.hyperlink = cell.value
        cell.value = 'View book'
        cell.style = 'Hyperlink'
    for letter in ['A', 'G']:
        for cell in ws[letter]:
            cell.alignment = Alignment(wrap_text=True, vertical='top')

    for cell in ws['H']:
        cell.alignment = Alignment(vertical='top')

    for letter in ['B', 'C', 'D', 'E', 'F']:
        for cell in ws[letter]:
            cell.alignment = Alignment(vertical='top', horizontal='center')
    for number in range(2, ws.max_row + 1):
        ws.row_dimensions[number].height = 45

    for cell in ws[1]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill(start_color='305496', fill_type='solid')

    for cell in ws['C'][1:]:
        cell.number_format = '£#,##0.00'
    wb.save(f"{OUTPUT_NAME}.xlsx")


def main():
    """Scrape the catalogue and save it as CSV and Excel."""
    books = scrape_all_books()
    df = pd.DataFrame(books, columns=COLUMNS)
    save_to_csv(df)
    save_to_xlsx(df)


if __name__ == '__main__':
    main()
