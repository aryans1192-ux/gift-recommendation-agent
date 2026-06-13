import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

    MODEL_NAME = os.getenv(
        "MODEL_NAME",
        "llama-3.3-70b-versatile",
    )

    MAX_RECOMMENDATIONS = int(
        os.getenv("MAX_RECOMMENDATIONS", 3)
    )

    CONFIDENCE_THRESHOLD = float(
        os.getenv("CONFIDENCE_THRESHOLD", 0.7)
    )

    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    # Search behaviour
    MAX_QUERIES = int(os.getenv("MAX_QUERIES", 5))
    PRODUCTS_PER_QUERY = int(os.getenv("PRODUCTS_PER_QUERY", 4))
    MAX_PRODUCTS_CONSIDERED = int(os.getenv("MAX_PRODUCTS_CONSIDERED", 12))


settings = Settings()
