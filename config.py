import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

class Config:

    DATA_FILE = BASE_DIR / "save.csv"
    
    DEFAULT_COIN = "BTC"
    UPDATE_INTERVAL = 2  

    
    LOG_FORMAT = "%(message)s"
    DATE_FORMAT = "[%X]"