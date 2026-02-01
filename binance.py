import logging
import os
import re
import subprocess
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import WebDriverException

from src.exceptions import ScraperError

logger = logging.getLogger(__name__)

class BinancePriceScraper:
    def __init__(self):
        self.driver = None
        self.driver_path = self._find_local_driver()
        
        if not self.driver_path:
            raise ScraperError("CRITICAL: EdgeDriver not found.")

        self._initialize_driver()

    def _find_local_driver(self) -> str:
       
        return "msedgedriver.exe"
        candidates = ["msedgedriver.exe", "./msedgedriver.exe", "./drivers/msedgedriver.exe"]
        base_dir = os.getcwd()
        for path in candidates:
            full = os.path.abspath(os.path.join(base_dir, path))
            if os.path.exists(full):
                return full
        return None

    def _initialize_driver(self):

        try:
            options = Options()
            options.add_argument("--headless")
            options.add_argument("--disable-gpu")
            options.add_argument("--log-level=3")
            options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
            
            service = Service(executable_path=self.driver_path)
            service.log_output = subprocess.DEVNULL
            
            self.driver = webdriver.Edge(service=service, options=options)
        except WebDriverException as e:
            raise ScraperError(f"Failed to launch browser: {e}")

    def scrape(self, coin_pair: str = "BTC_USDT") -> float:
        """
        Returns the float price directly. Does NOT save to CSV.
        """
        if not self.driver:
            raise ScraperError("Driver null")

        url = f"https://www.binance.com/en/trade/{coin_pair}?type=spot"
        
        try:
            self.driver.get(url)

            try:
                WebDriverWait(self.driver, 5).until(lambda d: "|" in d.title)
                price = self._parse_title(self.driver.title)
                if price:
                    return price
            except:
                pass


            # selectors = ["div[data-testid='spot-price']", ".showPrice", "div#nowPrice"]
            # for sel in selectors:
            #     try:
            #         element = WebDriverWait(self.driver, 2).until(
            #             EC.presence_of_element_located((By.CSS_SELECTOR, sel))
            #         )
            #         text = element.text.strip().replace("$", "").replace(",", "")
            #         if text and text[0].isdigit():
            #             return float(text)
            #     except:
            #         continue

            raise ScraperError("Could not find price on Binance")

        except Exception as e:
            raise ScraperError(f"Binance Scrape Error: {e}")

    def _parse_title(self, title: str) -> float:
        match = re.search(r"^([\d,]+\.?\d*)", title)
        if match:
            return float(match.group(1).replace(",", ""))
        return None

    def close(self):
        if self.driver:
            self.driver.quit()