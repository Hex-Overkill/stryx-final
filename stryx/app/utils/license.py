import secrets
from datetime import datetime, timedelta

def generate_license(days=365):
    return secrets.token_hex(16), datetime.utcnow() + timedelta(days=days)
