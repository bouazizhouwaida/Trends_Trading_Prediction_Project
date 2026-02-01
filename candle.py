from dataclasses import dataclass
from datetime import date

@dataclass
class Candle:
    date: date
    open: float
    high: float
    low: float
    close: float
    volume: int