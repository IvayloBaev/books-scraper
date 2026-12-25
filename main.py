from bs4 import BeautifulSoup
import requests
import csv
import re
import time
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

DELAY = 1
RATING = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}


def get_soup(url):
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

        link = 'https://books.toscrape.com/catalogue/' + title_tag['href']
        category, stock, description = get_book_information(link)

        results.append((title, price, availability, rating, link, category, stock, description))

    return results, has_next


def get_book_information(url):
    soup = get_soup(url)

    breadcrumb_tag = soup.find('ul', attrs={'class': 'breadcrumb'})
    breadcrumb_items = breadcrumb_tag.find_all('li')
    category = breadcrumb_items[2].text.strip()

    availability_tag = soup.find('p', attrs={'class': 'availability'})
    availability = availability_tag.text.strip()
    stock = re.search(r'\d+', availability)
    if stock is None:
        stock = 0
    else:
        stock = int(stock.group())

    description_tag = soup.find('div', attrs={'id': 'product_description'})
    if description_tag is not None:
        description = description_tag.find_next('p').text.replace('...more', '')
    else:
        description = 'No description is available'

    return category, stock, description


n = 1
has_next = True
all_books = []

while has_next:
    print(f"Page {n}")
    url = 'https://books.toscrape.com/catalogue/page-' + str(n) + ".html"
    books, has_next = get_books_from_page(url)
    all_books.extend(books)
    n += 1
print(len(all_books))
print(all_books[0])



df = pd.DataFrame(all_books, columns=['Book name', 'Price (£)', 'Availability', 'Rating out of 5', 'Book Url', 'Category',
                                  'Quantity left', 'Description'])
df = df[['Book name', 'Category', 'Price (£)', 'Rating out of 5', 'Quantity left', 'Availability', 'Description',
         'Book Url']]
df.to_csv("result.csv", index=False, encoding="utf-8-sig")
df.to_excel("result.xlsx", index=False)

wb = load_workbook("result.xlsx")
ws = wb['Sheet1']
ws.auto_filter.ref = ws.dimensions
ws.freeze_panes = 'A2'

ws.column_dimensions['A'].width = 45
ws.column_dimensions['B'].width = 20
ws.column_dimensions['C'].width = 15
ws.column_dimensions['D'].width = 20
ws.column_dimensions['E'].width = 20
ws.column_dimensions['F'].width = 15
ws.column_dimensions['G'].width = 90
ws.column_dimensions['H'].width = 14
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
wb.save('result.xlsx')
