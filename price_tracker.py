import requests
import os
import re
from bs4 import BeautifulSoup

class PriceTracer:
    def __init__(self, url):
        self.url = url
        self.user_agent = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36"
        }

        self.response = requests.get(url=self.url, headers=self.user_agent).text
        # Fetch webpage data
        self.soup = BeautifulSoup(self.response, "lxml")


    # Extract product title
    def product_title(self):
        res = self.soup.find("div", attrs={"id": "titleSection"})
        if res == None:
            return "Not able to print title"
        title = res.find("h1").find("span")
        if title is not None:
            return title.text.strip()
        else:
            return "Tag not found"
    
    # Extract product price
    def product_price(self):
        price = self.soup.find("span", attrs={"class": "a-price-whole"})
        
        if price is not None:
            # Clean up "1,234." -> 1234 (int) for comparison later
            cleaned = price.text.strip().replace(",", "").rstrip(".")
            if cleaned.isdigit():
                return int(cleaned)
            else:
                return "Tag not found"
    
    # Extract product image URL
    def product_url(self):
        img_tag = self.soup.find("img", attrs={"id": "landingImage"})
        if img_tag is not None:
            return img_tag['src']
        else:
            return "Image not found."
            
    
    # Download product image
    def download_image(self,img_url):
        if img_url == "Image not found.":
            print("Image not found, skipping download.")
            return
        
        # directory where to save images
        save_dir = "user"

        os.makedirs(save_dir, exist_ok=True)

        res = requests.get(url = img_url).content
        img_name = img_url.split('/')[-1]
        cleaned_name = re.sub(r"(\.(?:jpg|jpeg|png|webp)).*", r"\1", img_name)
        full_path = os.path.join(save_dir, cleaned_name)

        with open(full_path, "wb") as file:
            print(f"Downloaded and saved {img_name}")
            file.write(res)
    
    # Compare product price with a target price
    def compare_price(self, target_price, current_price):
        if current_price == "Tag not found":
            return "Couldn't fetch the price."
        elif current_price <= target_price:
            return f"Price dropped! Current Price: ₹{current_price}"
        else:
            return f"Waiting for price to drop below ₹{target_price}"


# For handling multiple product URLs 
def track_multiple(urls_with_targets):
    results = []
    for url, target_price in urls_with_targets:
        product = PriceTracer(url=url)
        title = product.product_title()
        current_price = product.product_price()
        status = product.compare_price(target_price,current_price)
        img_url = product.product_url()
        product.download_image(img_url)

        print(f"\nProduct: {title}")
        print(f"\nPrice: {current_price}")
        print(f"\n{status}")

        results.append({
            "url": url,
            "title": title,
            "current_price": current_price,
            "target_price": target_price,
            "status": status
        })

    return results


products_to_track = [
    ("https://www.amazon.in/dp/B0H4L5T84X", 35000),
    ("https://www.amazon.in/dp/B0DPS7FB4J", 42000),
    ("https://www.amazon.in/dp/B0F7R6V1LM", 48000),
]

# For handling multiple product URLs 
# track_multiple(products_to_track)

# For handling single product URLs
product = PriceTracer(url="https://www.amazon.in/dp/B0GZWDFQPN")
title = product.product_title()
current_price = product.product_price()
status = product.compare_price(8000,current_price)
img_url = product.product_url()

print(f"\nProduct: {title}")
print(f"\nPrice: {current_price}")
print(f"\n{status}")
product.download_image(img_url)