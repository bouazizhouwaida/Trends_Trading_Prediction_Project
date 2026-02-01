class CryptoPredictorError(Exception):
    """Base exception."""
    pass

class ScraperError(CryptoPredictorError):
    """Network or parsing failure."""
    pass

class NLPError(CryptoPredictorError):
    """Ollama/Sentiment failure."""
    pass