import time
import random
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support.expected_conditions import frame_to_be_available_and_switch_to_it, presence_of_element_located
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# --- تنظیمات اختصاصی برای لینک شما ---
SHORT_LINK = "https://linksterr.com/r/k45n2b/"
TOTAL_VISITS = 2000       # تعداد بازدید روزانه
LOG_FILE = "ubuntu_linksterr_bot.log"

# تنظیم لاگینگ
logging.basicConfig(
    filename=LOG_FILE, 
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def get_proxy():
    """دریافت پروکسی از کشورهای هدف"""
    try:
        url = "https://raw.githubusercontent.com/clarketm/proxy-list/master/proxy-list-raw.txt"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            proxies = [line for line in response.text.splitlines() if ':' in line]
            if proxies:
                return random.choice(proxies)
    except Exception as e:
        logging.warning(f"Proxy fetch error: {e}")
    return None

def setup_driver(proxy=None):
    """تنظیم مرورگر کروم مخصوص سرورهای لینوکس"""
    chrome_options = Options()
    
    # حالت Headless برای سرورهای بدون مانیتور
    chrome_options.add_argument("--headless=new")      
    chrome_options.add_argument("--no-sandbox")        
    chrome_options.add_argument("--disable-dev-shm-usage") 
    chrome_options.add_argument("--disable-blink-features=AutomationControlled") 
    
    user_agents = [
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    ]
    chrome_options.add_argument(f'user-agent={random.choice(user_agents)}')
    
    if proxy:
        chrome_options.add_argument(f'--proxy-server={proxy}')
        
    service = Service()  
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": """Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"""
    })
    
    return driver

def wait_for_ad_skip(driver):
    """انتظار هوشمند برای پایان تبلیغ و کلیک روی Skip"""
    try:
        iframe = WebDriverWait(driver, 15).until(
            frame_to_be_available_and_switch_to_it((By.TAG_NAME, "iframe"))
        )
        
        skip_selectors = ["#skip_button", ".skip-btn", "#continue_btn", ".close-btn", "button[data-dismiss='modal']"]
        
        clicked = False
        for selector in skip_selectors:
            try:
                button = driver.find_element(By.CSS_SELECTOR, selector)
                button.click()
                logging.info("Skip button clicked successfully.")
                clicked = True
                break
            except NoSuchElementException:
                continue
                
        if not clicked:
            logging.info("No skip button found, waiting for ad to close...")
            time.sleep(random.randint(15, 30))
            driver.switch_to.default_content()
            
    except TimeoutException:
        logging.error("Ad iframe did not load within time limit.")
        return False
    except Exception as e:
        logging.error(f"Error during ad skipping: {e}")
        return False
        
    return True

def simulate_human_behavior(driver):
    """شبیه‌سازی رفتار انسانی"""
    scroll_amounts = [random.randint(200, 800), random.randint(-200, -50)]
    for amount in scroll_amounts:
        driver.execute_script(f"window.scrollBy(0, {amount});")
        time.sleep(random.uniform(1, 3))

def visit_link():
    """اجرای یک چرخه بازدید کامل"""
    proxy = get_proxy()
    driver = setup_driver(proxy)
    
    try:
        logging.info(f"Starting visit with proxy: {proxy}")
        driver.get(SHORT_LINK)
        
        time.sleep(random.uniform(3, 6))
        simulate_human_behavior(driver)
        wait_for_ad_skip(driver)
        
        time.sleep(random.uniform(2, 4))
        logging.info("Visit completed successfully.")
        
    except Exception as e:
        logging.error(f"Visit failed: {e}")
    finally:
        driver.quit()

def main():
    logging.info(f"Bot started on Railway. Target: {TOTAL_VISITS} visits.")
    
    for i in range(TOTAL_VISITS):
        visit_link()
        
        delay = random.uniform(10, 90)
        time.sleep(delay)
        
        print(f"✅ Visit {i+1}/{TOTAL_VISITS} done. Next in {delay:.1f}s")

if __name__ == "__main__":
    main()