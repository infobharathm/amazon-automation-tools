from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import os

def download_baapstore_stock(email, password, download_dir):
    options = webdriver.ChromeOptions()
    prefs = {"download.default_directory": download_dir}
    options.add_experimental_option("prefs", prefs)
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--headless')  # ✅ REQUIRED for PythonAnywhere (no GUI)
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    wait = WebDriverWait(driver, 30)

    try:
        # Step 1: Open login page
        driver.get("https://reseller.baapstore.com/index.php?route=account/login")

        # Step 2: Login
        wait.until(EC.presence_of_element_located((By.ID, "input-email"))).click()
        driver.find_element(By.ID, "input-email").send_keys(email)
        driver.find_element(By.ID, "input-password").click()
        driver.find_element(By.ID, "input-password").send_keys(password)
        time.sleep(5)
        driver.find_element(By.XPATH, "//*[@id='content']/div/div[2]/div/form/input").click()

        # Step 3: Navigate to Smart Export Tool
        wait.until(EC.element_to_be_clickable((By.XPATH, "//*[@id='main-menu-item-5']/a/span"))).click()
        wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div/aside/div/section/ul/li[6]/a/span"))).click()

        # Step 4: Select All Categories
        wait.until(EC.presence_of_element_located((By.XPATH, "//*[@id='categoryform']/div/div/div/div/div/label/b/input"))).click()

        # Step 5: Select Lifetime
        wait.until(EC.presence_of_element_located((By.XPATH, "//*[@id='categoryform']/div/div/div/div/div[2]/div/label[3]/input"))).click()

        # Step 6: Export Now
        wait.until(EC.presence_of_element_located((By.XPATH, "//*[@id='categoryform']/div/div/div/div[4]/button"))).click()
        time.sleep(60)

        # Step 7: Go to Export/Download Status
        wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Export/Download Status"))).click()

        # Step 8: Download
        wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Download"))).click()
        print("✅ File download triggered successfully.")
        time.sleep(10)

    except Exception as e:
        print(f"❌ Error: {e}")

    finally:
        driver.quit()

if __name__ == "__main__":
    EMAIL = "beastofcloudhelp@gmail.com"
    PASSWORD = "Pundai2004$"
    DOWNLOAD_DIR = os.getcwd()

    download_baapstore_stock(EMAIL, PASSWORD, DOWNLOAD_DIR)
