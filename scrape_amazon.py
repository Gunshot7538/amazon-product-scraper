from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import os

# create data folder if not exists
os.makedirs("data", exist_ok=True)

options = Options()
options.add_argument(
    "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
)

driver = webdriver.Chrome(options=options)
driver.implicitly_wait(10)

query = "laptop"
file = 0

for page in range(1, 20):

    url = f"https://www.amazon.in/s?k={query}&page={page}"
    driver.get(url)

    elems = driver.find_elements(By.CLASS_NAME, "puis-card-container")

    print(f"Page {page} → {len(elems)} items found")

    for elem in elems:

        html = elem.get_attribute("outerHTML")

        path = f"data/{query}_{file}.html"

        with open(path, "w", encoding="utf-8") as f:
            f.write(html)

        file += 1

    time.sleep(2)

driver.quit()

print("Scraping completed")