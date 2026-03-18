import random
import string
from app.config import settings


def generate_short_code(length: int = None) -> str:
    """Generate a random alphanumeric short code."""
    length = length or settings.SHORT_CODE_LENGTH
    chars = string.ascii_lowercase + string.digits
    return "".join(random.choices(chars, k=length))
