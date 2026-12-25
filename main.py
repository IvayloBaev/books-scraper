from bs4 import BeautifulSoup
import requests
import csv

url = 'https://books.toscrape.com/'

response = requests.get(url)

soup = BeautifulSoup(response.text, "html.parser")

books = soup.find_all('article', attrs={'class': 'product_pod'})

print(len(books))

