from bs4 import BeautifulSoup
import requests
import csv

url = 'https://books.toscrape.com/'


def get_books_from_page(url):
    response = requests.get(url)
    response.encoding = 'utf-8'
    print(response.status_code)
    soup = BeautifulSoup(response.text, "html.parser")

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

        link = title_tag['href']

        results.append((title, price, availability, rating, link))

    return results


books = get_books_from_page(url)
print(books[0])
