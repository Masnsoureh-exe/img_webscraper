from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium import webdriver
from PIL import Image
import requests
import time
import io
import os


PATH = r"C:\Program Files (x86)\chromedriver.exe"
service = Service(executable_path=PATH)
driver = webdriver.Chrome(service=service)

def get_images_from_google(driver, delay, max_images):

    def scroll_down(driver):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(delay)

    url = "https://www.google.com/search?q=cat&tbm=isch"
    driver.get(url)
    
    img_urls = set()
    processed_thumbnails = set()  # Track which thumbnails we've already clicked
    
    while len(img_urls) < max_images:
        scroll_down(driver)
        
        # Wait for thumbnails to load
        thumbnails = WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "eA0Zlc"))
        )
        
        for thumbnail in thumbnails:
            if len(img_urls) >= max_images:
                break
                
            # Skip if we've already processed this thumbnail
            thumbnail_id = thumbnail.id
            if thumbnail_id in processed_thumbnails:
                continue
                
            try:
                # Scroll thumbnail into view and click
                driver.execute_script("arguments[0].scrollIntoView();", thumbnail)
                thumbnail.click()
                time.sleep(delay)
                
                # Wait for the main image to load and get the high-resolution URL
                main_image = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "img.sFlh5c, img.r48jcc, img.n3VNCb"))
                )
                
                src = main_image.get_attribute('src')
                
                # Check if it's a valid HTTP URL (not a base64 data URI)
                if src and src.startswith('http'):
                    img_urls.add(src)
                    processed_thumbnails.add(thumbnail_id)  # Mark as processed
                    print(f"Found {len(img_urls)}: {src[:60]}...")
                
            except Exception as e:
                print(f"Error processing thumbnail: {e}")
                continue
    
    return img_urls

def download_image(download_path, url, file_name):
    try:
        # Create directory if it doesn't exist
        os.makedirs(download_path, exist_ok=True)
        
        image_content = requests.get(url).content
        image_file = io.BytesIO(image_content)
        image = Image.open(image_file)
        file_path = os.path.join(download_path, file_name)

        with open(file_path, "wb") as f:
            image.save(f, "JPEG")

        print(f"Successfully downloaded {file_name}")

    except Exception as e:
        print(f'Failed to download {url} - {e}')

# Main execution
try:
    urls = get_images_from_google(driver, 1, 20)
    print(f"Found URLs: {urls}")
    
    # Download the images
    for i, url in enumerate(urls):
        download_image("downloaded_images", url, f"cat_{i+1}.jpg")
        
finally:
    driver.quit()