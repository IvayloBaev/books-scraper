from bs4 import BeautifulSoup
import requests
import csv

url = 'https://books.toscrape.com/'
response = requests.get(url)
print(response.status_code)
soup = BeautifulSoup(response.text, "html.parser")

books = soup.find_all('article', attrs={'class': 'product_pod'})

first_book = books[0]

h3_tag = first_book.find('h3')
title_tag = h3_tag.find('a')
book_name = title_tag["title"]

price = first_book.find('p', attrs={'class': 'price_color'})
price_cost = price.text

availability = first_book.find('p', attrs={'class': 'availability'})
avail = availability.text.strip()

rating_tag = first_book.find('p', attrs={'class': 'star-rating'})
rating = rating_tag['class'][1]

print(book_name)
print(avail)
print(price_cost)
print(rating)