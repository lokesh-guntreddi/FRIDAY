import logging

_FORM_MODE = {"active": False}


def enter_form_mode():
    """Soft switch to reduce voice spam during form filling."""
    _FORM_MODE["active"] = True
    logging.info("[FORM HARDENING] Entering form mode (voice throttled)")


def exit_form_mode():
    _FORM_MODE["active"] = False
    logging.info("[FORM HARDENING] Exiting form mode")


def form_mode_active() -> bool:
    return _FORM_MODE.get("active", False)

