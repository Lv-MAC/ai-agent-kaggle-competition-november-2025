"""Configuration for the Research/Data Analysis Assistant."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration."""

    # API Keys
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

    # Paths
    ROOT_DIR = Path(__file__).parent.parent
    DATA_DIR = ROOT_DIR / "data"
    LOGS_DIR = ROOT_DIR / "logs"

    # Model Settings
    MODEL_NAME = "gemini-2.5-flash-lite"
    TEMPERATURE = 0.7
    MAX_TOKENS = 8192

    # Agent Settings
    MAX_ITERATIONS = 10
    ENABLE_MEMORY = True
    MEMORY_MAX_TOKENS = 4000

    # Logging
    LOG_LEVEL = "INFO"
    ENABLE_TRACING = True

    @classmethod
    def validate(cls):
        """Validate configuration."""
        if not cls.GOOGLE_API_KEY:
            raise ValueError(
                "GOOGLE_API_KEY not found. "
                "Please set it in .env file or environment variables."
            )

        # Create directories if they don't exist
        cls.DATA_DIR.mkdir(exist_ok=True)
        cls.LOGS_DIR.mkdir(exist_ok=True)
