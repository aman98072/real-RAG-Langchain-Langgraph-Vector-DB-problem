import os
from dotenv import load_dotenv

# Load .env file once
load_dotenv()


def get_env(key: str, required: bool = True, default=None):
    """
    Fetch environment variable safely.

    :param key: Environment variable name
    :param required: Whether the variable is mandatory
    :param default: Default value if not required
    """

    value = os.getenv(key, default)
    if required and value is None:
        raise RuntimeError(f"Environment variable '{key}' is not set")

    return value


# ---- Application env variables ----

OPENAI_API_KEY = get_env("OPENAI_API_KEY")
QDRANT_URL = get_env("QDRANT_DB_URL")
REDIS_URL = get_env("REDIS_URL")
ENVIRONMENT = get_env("ENVIRONMENT", required=False, default="local")
