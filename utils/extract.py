import requests
from bs4 import BeautifulSoup
from bs4.element import NavigableString, Tag
import time
from datetime import datetime
import re

def scrape_single_page(url):
    """Scrape data dari satu halaman website."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        products = []

        # Cari semua h3 yang merupakan title produk
        title_tags = soup.find_all('h3')

        for title_tag in title_tags:
            title = title_tag.get_text().strip()
            if not title or title == 'Fashion Products':
                continue

            # Kumpulkan konten sampai h3 selanjutnya
            content_parts = []
            for sibling in title_tag.next_siblings:
                if isinstance(sibling, Tag) and sibling.name == 'h3':
                    break
                if isinstance(sibling, NavigableString):
                    text = sibling.strip()
                elif isinstance(sibling, Tag):
                    text = sibling.get_text(separator=' ', strip=True)
                else:
                    text = ''
                if text:
                    content_parts.append(text)

            block_text = ' '.join(content_parts)

            # Extract field dengan regex supaya teks multiline bisa ter-handle
            price_match = re.search(r'(\$\d+(?:\.\d{2})?|Price Unavailable)', block_text)
            rating_match = re.search(r'(Rating: ⭐\s*(?:\d+(?:\.\d+)?|Invalid Rating|Not Rated)\s*/\s*5|Rating: Not Rated|Rating: Invalid Rating)', block_text)
            colors_match = re.search(r'(\d+)\s*Colors?', block_text)
            size_match = re.search(r'Size:\s*([A-Za-z0-9]+)', block_text)
            gender_match = re.search(r'Gender:\s*([A-Za-z]+)', block_text)

            product = {
                'Title': title,
                'Price': price_match.group(1).strip() if price_match else 'Price Unavailable',
                'Rating': rating_match.group(1).strip() if rating_match else 'Rating: Invalid Rating',
                'Colors': f"{colors_match.group(1)} Colors" if colors_match else '0 Colors',
                'Size': f"Size: {size_match.group(1)}" if size_match else 'Size: Unknown',
                'Gender': f"Gender: {gender_match.group(1)}" if gender_match else 'Gender: Unknown'
            }

            products.append(product)
        
        return products
    
    except requests.RequestException as e:
        print(f"Error saat mengakses {url}: {e}")
        return []
    except Exception as e:
        print(f"Error saat parsing {url}: {e}")
        return []

def scrape_all_pages(base_url='https://fashion-studio.dicoding.dev', max_pages=50):
    """Scrape data dari semua halaman (1 sampai max_pages)."""
    all_products = []
    timestamp = datetime.now()
    
    for page in range(1, max_pages + 1):
        if page == 1:
            url = base_url
        else:
            url = f"{base_url}/page{page}"
        
        print(f"Scraping halaman {page}: {url}")
        products = scrape_single_page(url)
        
        if not products:
            print(f"Tidak ada produk di halaman {page}, menghentikan scraping.")
            break
        
        # Tambahkan timestamp ke setiap produk
        for product in products:
            product['timestamp'] = timestamp
        
        all_products.extend(products)
        
        # Delay untuk menghindari rate limiting
        time.sleep(1)
    
    print(f"Total produk yang di-scrape: {len(all_products)}")
    return all_products

def extract_data():
    """Fungsi utama untuk ekstraksi data."""
    try:
        print("Memulai ekstraksi data dari Fashion Studio...")
        data = scrape_all_pages()
        print(f"Ekstraksi selesai! Jumlah data mentah: {len(data)}")
        return data
    except Exception as e:
        print(f"Terjadi kesalahan fatal pada ekstraksi: {e}")
        return []