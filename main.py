from bs4 import BeautifulSoup
import requests
import csv
import re
import time
DELAY = 1
RATING = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}


def get_books_from_page(url):
    time.sleep(DELAY)
    response = requests.get(url)
    response.encoding = 'utf-8'
    soup = BeautifulSoup(response.text, "html.parser")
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
    time.sleep(DELAY)
    response = requests.get(url)
    response.encoding = 'utf-8'
    soup = BeautifulSoup(response.text, "html.parser")

    breadcrumb_tag = soup.find('ul', attrs={'class': 'breadcrumb'})
    breadcrumb_items = breadcrumb_tag.find_all('li')
    category = breadcrumb_items[2].text.strip()


    availability_tag = soup.find('p', attrs={'class': 'availability'})
    availability = availability_tag.text.strip()
    stock = int(re.search(r'\d+', availability).group())

    description_tag = soup.find('div', attrs={'id': 'product_description'})
    description = description_tag.find_next('p').text.replace('...more', '')

    return category, stock, description


n = 1
has_next = True
all_books = []

# while has_next:
#     url = 'https://books.toscrape.com/catalogue/page-' + str(n) + ".html"
#     books, has_next = get_books_from_page(url)
#     all_books.extend(books)
#     n += 1
# print(len(all_books))
# print(all_books[0])

books, has_next = get_books_from_page('https://books.toscrape.com/catalogue/page-1.html')
print(len(books))
print(books[0])




