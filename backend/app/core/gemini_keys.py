import os
import time
import threading
from dotenv import load_dotenv

load_dotenv()

# Collect 5 keys: GEMINI_API_KEY, _2, _3, _4, _5
_KEYS = []
for suffix in ["", "_2", "_3", "_4", "_5"]:
    k = os.getenv(f"GEMINI_API_KEY{suffix}")
    if k and k.strip() and "your_gemini" not in k:
        _KEYS.append(k.strip())

if not _KEYS:
    _KEYS = [os.getenv("GEMINI_API_KEY") or ""]

_lock = threading.Lock()
_idx = 0
_last_call_ts = 0.0

def get_next_key() -> str:
    global _idx
    with _lock:
        key = _KEYS[_idx % len(_KEYS)]
        _idx = (_idx + 1) % len(_KEYS)
        return key

def get_keys_count() -> int:
    return len([k for k in _KEYS if k])

def rate_limit_wait():
    """Sleep to respect GEMINI_RATE_LIMIT_SECONDS between calls."""
    global _last_call_ts
    try:
        delay = float(os.getenv("GEMINI_RATE_LIMIT_SECONDS", "60"))
    except:
        delay = 60.0
    if delay <= 0:
        return
    with _lock:
        now = time.time()
        elapsed = now - _last_call_ts
        if elapsed < delay:
            sleep_for = delay - elapsed
            # Release lock while sleeping to not block other threads
            # Use simple sleep outside lock? For simplicity, sleep with lock
            time.sleep(sleep_for)
        _last_call_ts = time.time()

def peek_keys_masked() -> str:
    masked = []
    for k in _KEYS:
        if len(k) > 12:
            masked.append(f"{k[:8]}...{k[-4:]}")
        else:
            masked.append("***")
    return ", ".join(masked)
