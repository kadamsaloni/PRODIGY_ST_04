import os
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.safari.options import Options as SafariOptions
from selenium.webdriver.edge.options import Options as EdgeOptions

USERNAME = os.environ.get("BROWSERSTACK_USERNAME")
ACCESS_KEY = os.environ.get("BROWSERSTACK_ACCESS_KEY")
HUB_URL = f"https://{USERNAME}:{ACCESS_KEY}@hub-cloud.browserstack.com/wd/hub"

TARGET_URL = "https://the-internet.herokuapp.com/login"

BROWSERS = [
    {
        "name": "Chrome on Windows 11",
        "options": ChromeOptions(),
        "bstack": {"os": "Windows", "osVersion": "11", "browserVersion": "latest"},
    },
    {
        "name": "Firefox on Windows 11",
        "options": FirefoxOptions(),
        "bstack": {"os": "Windows", "osVersion": "11", "browserVersion": "latest"},
    },
    {
        "name": "Safari on macOS Sonoma",
        "options": SafariOptions(),
        "bstack": {"os": "OS X", "osVersion": "Sonoma", "browserVersion": "latest"},
    },
    {
        "name": "Edge on Windows 11",
        "options": EdgeOptions(),
        "bstack": {"os": "Windows", "osVersion": "11", "browserVersion": "latest"},
    },
]

def mark_status(driver, status, reason):
    script = 'browserstack_executor: ' + json.dumps({
        "action": "setSessionStatus",
        "arguments": {"status": status, "reason": reason}
    })
    driver.execute_script(script)

def run_login_test(config):
    options = config["options"]
    bstack_options = {
        **config["bstack"],
        "projectName": "Prodigy Infotech Task-04",
        "buildName": "Cross-Browser Login Tests",
        "sessionName": config["name"],
    }
    options.set_capability("bstack:options", bstack_options)

    print(f"Running: {config['name']}...")
    driver = None
    try:
        driver = webdriver.Remote(command_executor=HUB_URL, options=options)
        driver.get(TARGET_URL)

        wait = WebDriverWait(driver, 10)
        user_input = wait.until(EC.visibility_of_element_located((By.ID, "username")))
        pass_input = driver.find_element(By.ID, "password")
        login_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")

        user_input.send_keys("tomsmith")
        pass_input.send_keys("SuperSecretPassword!")
        login_btn.click()

        flash = wait.until(EC.visibility_of_element_located((By.ID, "flash")))
        if "You logged into a secure area!" in flash.text:
            print(f"  [PASS] {config['name']}")
            mark_status(driver, "passed", "Login succeeded and confirmation message appeared.")
        else:
            print(f"  [FAIL] {config['name']} - Unexpected message: {flash.text.strip()}")
            mark_status(driver, "failed", f"Unexpected flash message: {flash.text.strip()}")

    except Exception as e:
        print(f"  [ERROR] {config['name']} -> {e}")
        if driver:
            mark_status(driver, "failed", str(e)[:250])
    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    if not USERNAME or not ACCESS_KEY:
        raise ValueError("Set BROWSERSTACK_USERNAME and BROWSERSTACK_ACCESS_KEY first.")
    for cfg in BROWSERS:
        run_login_test(cfg)
