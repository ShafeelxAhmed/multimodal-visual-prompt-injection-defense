import threading


_DISABLED_PROJECTION_LOCK = threading.Lock()
_DISABLED_PROJECTION_CACHE = None


class DisabledSecurityProject:
    def __init__(self):
        self.decision = "allow"
        self.disabled = True
        self.metadata = {"input_type": "disabled", "extraction": {}, "llm_analysis": {}}


def peek_disabled_projection():
    return _DISABLED_PROJECTION_CACHE


def clear_disabled_projection():
    global _DISABLED_PROJECTION_CACHE
    with _DISABLED_PROJECTION_LOCK:
        _DISABLED_PROJECTION_CACHE = None


def build_disabled_projection():
    global _DISABLED_PROJECTION_CACHE
    with _DISABLED_PROJECTION_LOCK:
        if _DISABLED_PROJECTION_CACHE is None:
            _DISABLED_PROJECTION_CACHE = DisabledSecurityProject()
        return _DISABLED_PROJECTION_CACHE
