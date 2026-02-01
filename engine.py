import logging
import csv
import os
from datetime import datetime

from src.config import Config
from src.exceptions import CryptoPredictorError, ScraperError

from src.models.model import RandomForestPricePredictor
from src.scraper.binance import BinancePriceScraper

logger = logging.getLogger(__name__)


class CryptoPredictorEngine:
    def __init__(self):
        try:
            logger.info("Initializing Prediction Engine...")

            self.price_scraper = BinancePriceScraper()

            self.model = RandomForestPricePredictor()

            self._ensure_csv_exists()

            logger.info("Engine initialized successfully.")

        except Exception as e:
            logger.critical(f"Failed to initialize Engine: {e}")
            raise CryptoPredictorError(f"Engine Init Error: {e}")

    def _ensure_csv_exists(self):
        """Creates save.csv with headers if missing."""
        if not os.path.exists(Config.DATA_FILE):
            with open(Config.DATA_FILE, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["timestamp", "coin_pair", "price"])

    def _save_price_to_csv(self, coin_pair: str, price: float):
        """Append new scraped price to CSV."""
        timestamp = datetime.now().isoformat()

        with open(Config.DATA_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([timestamp, coin_pair, price])

        return timestamp

    def run_prediction_pipeline(self, coin_slug: str) -> dict:
        """
        Main pipeline:
        1. Scrape price
        2. Save CSV
        3. Train model
        4. Predict next price
        """

        # Convert slug to Binance pair
        symbol_pair = (
            f"{coin_slug.upper()}_USDT"
        )

        try:
            logger.info(f"Step 1: Scraping price for {symbol_pair}...")
            current_price = self.price_scraper.scrape(coin_pair=symbol_pair)

            if current_price is None:
                raise ScraperError("Returned price was None")

            logger.info(f"Step 2: Saving price ${current_price:,.2f} to CSV...")
            timestamp = self._save_price_to_csv(symbol_pair, current_price)

            logger.info("Step 3: Training RandomForest model...")
            self.model.load_training_data(Config.DATA_FILE, symbol_pair)

            logger.info("Step 4: Predicting next price...")
            predicted_price = self.model.predict_next_price()

            change_pct = ((predicted_price - current_price) / current_price) * 100

            return {
                "coin": coin_slug,
                "current_price": current_price,
                "predicted_price": predicted_price,
                "change_pct": change_pct,
                "timestamp": timestamp,
            }

        except ScraperError as e:
            logger.error(f"Scraping failed: {e}")
            raise e

        except Exception as e:
            logger.exception("Unexpected error in prediction pipeline")
            raise CryptoPredictorError(f"Pipeline failed: {e}")

    def close(self):
        """Close scraper cleanly."""
        if hasattr(self, "price_scraper") and hasattr(self.price_scraper, "close"):
            self.price_scraper.close()
