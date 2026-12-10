import os

from dotenv import load_dotenv

# backend/.env file theke key, model ar admin password pore
load_dotenv()


def get_openrouter_settings() -> dict:
    return {
        "api_key": os.getenv("OPENROUTER_API_KEY", ""),
        "model": os.getenv("OPENROUTER_MODEL", "openrouter/free"),
    }


def get_admin_password() -> str:
    return os.getenv("ADMIN_PASSWORD", "")