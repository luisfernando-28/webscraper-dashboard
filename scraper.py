import requests
from bs4 import BeautifulSoup
import csv
import os
from time import sleep

BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"
OUTPUT_DIR = "data"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "books.csv")


def get_page_html(page_number: int) -> str:
    url = BASE_URL.format(page_number)
    response = requests.get(url, timeout=10)
    # Se a página não existir mais (404), vai lançar erro
    if response.status_code == 404:
        return ""
    response.raise_for_status()
    return response.text


def parse_books_from_html(html: str):
    soup = BeautifulSoup(html, "html.parser")
    books_data = []

    # Cada livro está num <article class="product_pod">
    for article in soup.select("article.product_pod"):
        title = article.h3.a["title"].strip()

        # Ex: '£51.77'
        price_text = article.select_one("p.price_color").get_text(strip=True)
        # Remove símbolo e converte pra float
        price_str = (
            price_text.replace("£", "")
            .replace("Â", "")  # às vezes vem bug de encoding
            .replace(",", "")
            .strip()
        )
        try:
            price = float(price_str)
        except ValueError:
            price = None

        # Ex: <p class="star-rating Three">
        rating_classes = article.select_one("p.star-rating")["class"]
        # ['star-rating', 'Three']
        rating_text = rating_classes[1] if len(rating_classes) > 1 else "Zero"

        # Disponibilidade
        availability_tag = article.select_one("p.instock.availability")
        availability = availability_tag.get_text(strip=True) if availability_tag else ""

        # Link relativo
        relative_link = article.h3.a["href"]
        # Alguns links começam com "../../../", vamos só guardar o relativo
        book_url = relative_link

        books_data.append(
            {
                "title": title,
                "price": price,
                "rating_text": rating_text,
                "availability": availability,
                "url": book_url,
            }
        )

    return books_data


def scrape_all_pages(max_pages: int = 5):
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR, exist_ok=True)

    all_books = []

    for page in range(1, max_pages + 1):
        print(f"📄 Coletando página {page}...")
        html = get_page_html(page)
        if not html:
            print("❌ Página não encontrada, parando scraping.")
            break

        books = parse_books_from_html(html)
        if not books:
            print("Nenhum livro encontrado nesta página, parando scraping.")
            break

        all_books.extend(books)
        # Pausa pequena para ser educado com o servidor
        sleep(1)

    # Salvar em CSV
    fieldnames = ["title", "price", "rating_text", "availability", "url"]

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_books)

    print(f"✅ Scraping finalizado! {len(all_books)} livros salvos em {OUTPUT_FILE}")


if __name__ == "__main__":
    scrape_all_pages(max_pages=5)