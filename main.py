from bs4 import BeautifulSoup
import requests
import csv

url = 'https://books.toscrape.com/'

response = requests.get(url)

soup = BeautifulSoup(response.text, "html.parser")

books = soup.find_all('article', attrs={'class': 'product_pod'})

first_book = books[0]

h3_tag = first_book.find('h3')
book_title = h3_tag.find('a')
book_name = book_title["title"]
print(book_name)

