from bs4 import BeautifulSoup
import requests
import csv
import re



def get_books_from_page(url):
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
        price = price_tag.text

        availability_tag = book.find('p', attrs={'class': 'availability'})
        availability = availability_tag.text.strip()

        rating_tag = book.find('p', attrs={'class': 'star-rating'})
        rating = rating_tag['class'][1]

        link = 'https://books.toscrape.com/catalogue/' + title_tag['href']

        results.append((title, price, availability, rating, link))

    return results, has_next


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

book_url = 'https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html'
response = requests.get(book_url)
response.encoding = 'utf-8'
soup = BeautifulSoup(response.text, "html.parser")

breadcrumb_tag = soup.find('ul', attrs={'class': 'breadcrumb'})
breadcrumb_items = breadcrumb_tag.find_all('li')
category = breadcrumb_items[2].text.strip()
print(category)

availability_tag = soup.find('p', attrs={'class': 'availability'})
availability = availability_tag.text.strip()
stock = int(re.search(r'\d+', availability).group())


description_tag = soup.find('div', attrs={'id': 'product_description'})
description = description_tag.find_next('p').text
print(description)