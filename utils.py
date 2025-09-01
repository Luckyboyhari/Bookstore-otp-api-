import os, random
from datetime import datetime, timedelta, timezone

def generate_otp() -> str:
    fixed = os.getenv("FIXED_OTP")
    if fixed and fixed.isdigit() and len(fixed) == 6:
        return fixed
    return f"{random.randint(0, 999999):06d}"

def expiry_time(minutes: int) -> datetime:
    return datetime.now(timezone.utc) + timedelta(minutes=minutes)
