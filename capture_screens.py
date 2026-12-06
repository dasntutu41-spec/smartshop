"""Capture live demo screenshots of the SmartShop AI React + Django app."""
import os
import time

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "screenshots_django")
os.makedirs(OUT, exist_ok=True)
BASE = "http://localhost:5173"


def make_driver():
    opts = Options()
    opts.binary_location = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    for arg in ("--headless=new", "--window-size=1440,1000", "--force-device-scale-factor=1.4",
                "--hide-scrollbars", "--disable-gpu"):
        opts.add_argument(arg)
    return webdriver.Chrome(options=opts)


def shot(driver, name):
    time.sleep(0.6)
    driver.save_screenshot(os.path.join(OUT, name + ".png"))
    print("  saved", name)


def wait_css(driver, sel, timeout=15):
    return WebDriverWait(driver, timeout).until(EC.presence_of_element_located((By.CSS_SELECTOR, sel)))


def main():
    d = make_driver()
    try:
        # 1. Home page
        d.get(BASE + "/")
        wait_css(d, ".hero")
        wait_css(d, ".card")
        shot(d, "01_home")

        # 2. AI semantic search results
        d.get(BASE + "/products?q=warm%20clothes%20for%20winter")
        wait_css(d, ".ai-box")
        wait_css(d, ".card")
        shot(d, "02_ai_search")

        # budget-search evidence
        d.get(BASE + "/products?q=gifts%20under%2050")
        wait_css(d, ".ai-box")
        shot(d, "03_ai_search_budget")

        # 4. Product detail + AI review summary
        d.get(BASE + "/products/8")
        wait_css(d, ".ai-box")
        wait_css(d, ".detail")
        shot(d, "04_product_detail_ai_summary")

        # 5. Chatbot conversation
        d.get(BASE + "/")
        wait_css(d, ".chat-fab")
        d.find_element(By.CSS_SELECTOR, ".chat-fab").click()
        box = wait_css(d, ".chat-input input")
        box.send_keys("find me wireless headphones")
        d.find_element(By.CSS_SELECTOR, ".chat-input button").click()
        WebDriverWait(d, 15).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".chat-card")))
        box = d.find_element(By.CSS_SELECTOR, ".chat-input input")
        box.send_keys("what is your shipping policy?")
        d.find_element(By.CSS_SELECTOR, ".chat-input button").click()
        WebDriverWait(d, 15).until(lambda x: len(x.find_elements(By.CSS_SELECTOR, ".msg.bot")) >= 3)
        shot(d, "05_chatbot")

        # 6. Add to cart -> cart page
        d.get(BASE + "/products")
        wait_css(d, ".card button")
        buttons = d.find_elements(By.CSS_SELECTOR, ".card button")
        buttons[0].click()
        buttons[1].click()
        d.get(BASE + "/cart")
        wait_css(d, ".cart-row")
        shot(d, "06_cart")

        # 7. Checkout filled
        d.get(BASE + "/checkout")
        wait_css(d, ".field input")
        fields = d.find_elements(By.CSS_SELECTOR, ".field input, .field textarea")
        fields[0].send_keys("Iskandar Bin Hussin")
        fields[1].send_keys("iskandar@example.com")
        d.find_element(By.CSS_SELECTOR, ".field textarea").send_keys("123 Demo Street, Singapore 123456")
        shot(d, "07_checkout")

        # place the order
        d.find_element(By.CSS_SELECTOR, ".btn.accent").click()
        WebDriverWait(d, 15).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".success-banner")))
        shot(d, "08_order_success")

        # 9. Orders page
        d.get(BASE + "/orders")
        wait_css(d, ".card")
        shot(d, "09_orders")

        # 10. Admin login + dashboard
        d.get(BASE + "/admin")
        wait_css(d, ".login-box input")
        inputs = d.find_elements(By.CSS_SELECTOR, ".login-box input")
        inputs[0].clear(); inputs[0].send_keys("admin")
        inputs[1].clear(); inputs[1].send_keys("admin123")
        d.find_element(By.CSS_SELECTOR, ".login-box button").click()
        wait_css(d, ".kpis")
        time.sleep(1.2)
        shot(d, "10_admin_dashboard")

        # 11. Admin AI description generator
        d.find_elements(By.CSS_SELECTOR, ".summary-card input")[0]  # ensure loaded
        inputs = d.find_elements(By.CSS_SELECTOR, ".summary-card .field input")
        inputs[0].send_keys("Wireless Charging Pad")
        inputs[1].send_keys("wireless charging, slim, LED indicator")
        inputs[2].send_keys("39.99")
        d.find_element(By.CSS_SELECTOR, ".summary-card .btn.accent").click()
        WebDriverWait(d, 15).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".ai-box")))
        shot(d, "11_admin_ai_describe")

        # 12. Django REST browsable API
        d.get("http://127.0.0.1:8000/api/ai/search/?q=warm+winter+clothes")
        time.sleep(1.0)
        shot(d, "12_drf_api")
    finally:
        d.quit()
    print("Done ->", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
