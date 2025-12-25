"""
DOM-based browser actions using Playwright CDP.
Non-destructive, DOM-first, with graceful fallbacks.
"""

import logging
from typing import Optional

import threading
import asyncio

try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logging.warning("[DOM ACTIONS] Playwright not available for CDP actions.")


def _run_async(func, *args, **kwargs):
    """Run an async function in a dedicated thread and return result."""
    result = {"value": None}

    def runner():
        try:
            result["value"] = asyncio.run(func(*args, **kwargs))
        except Exception as e:
            logging.debug(f"[DOM ACTIONS] Async runner error: {e}")
            result["value"] = None

    t = threading.Thread(target=runner, daemon=True)
    t.start()
    t.join(timeout=6)
    return result["value"]


_apw = None
_abrowser = None


async def _aget_browser():
    """Ensure a shared async Playwright browser connection is available."""
    global _apw, _abrowser
    if not PLAYWRIGHT_AVAILABLE:
        return None
    try:
        if _apw is None:
            _apw = await async_playwright().start()
        if _abrowser is None:
            _abrowser = await _apw.chromium.connect_over_cdp("http://127.0.0.1:9222")
        return _abrowser
    except Exception as e:
        logging.debug(f"[DOM ACTIONS] CDP connect failed: {e}")
        _apw = None
        _abrowser = None
        return None


async def _aget_page():
    """Connect to existing Chrome over CDP and return the first page (async)."""
    browser = await _aget_browser()
    if not browser:
        return None
    try:
        if not browser.contexts:
            return None
        ctx = browser.contexts[0]
        if not ctx.pages:
            return None
        return ctx.pages[0]
    except Exception as e:
        logging.debug(f"[DOM ACTIONS] get_page failed: {e}")
        return None


def _get_page():
    """Threaded wrapper to get page via async Playwright, safe even if an event loop is running."""
    return _run_async(_aget_page)


def click_first_search_result() -> bool:
    """Click the first Google search result via DOM."""
    page = _get_page()
    if not page:
        return False
    try:
        el = page.query_selector("a h3")
        anchor = None
        if el:
            anchor = el.evaluate_handle("el => el.closest('a')")
        if not anchor:
            anchor = page.query_selector("a[href]:not([href^='#'])")
        if not anchor:
            return False
        anchor.click(timeout=3000)
        page.wait_for_load_state("domcontentloaded", timeout=5000)
        logging.info("[DOM ACTIONS] Clicked first search result via DOM")
        return True
    except Exception as e:
        logging.debug(f"[DOM ACTIONS] click_first_search_result failed: {e}")
        return False


def yt_play_first_video_dom() -> bool:
    """Play first YouTube video in results/home via DOM."""
    page = _get_page()
    if not page:
        return False
    url = page.url or ""
    if "youtube" not in url.lower():
        return False
    selectors = [
        "ytd-video-renderer a#thumbnail",
        "a#video-title",
    ]
    for sel in selectors:
        try:
            el = page.query_selector(sel)
            if el:
                el.click(timeout=3000)
                page.wait_for_load_state("domcontentloaded", timeout=5000)
                logging.info("[DOM ACTIONS] YouTube first video clicked via DOM")
                return True
        except Exception:
            continue
    return False


def yt_open_comments_dom() -> bool:
    """Scroll to comments on YouTube via DOM."""
    page = _get_page()
    if not page:
        return False
    if "youtube" not in (page.url or "").lower():
        return False
    try:
        found = page.evaluate(
            """() => {
                const c = document.querySelector('#comments');
                if (c) { c.scrollIntoView({behavior:'smooth', block:'center'}); return true; }
                return false;
            }"""
        )
        if found:
            logging.info("[DOM ACTIONS] Scrolled to comments via DOM")
            return True
    except Exception as e:
        logging.debug(f"[DOM ACTIONS] yt_open_comments_dom failed: {e}")
    return False


def yt_like_video_dom() -> bool:
    """Like YouTube video via DOM."""
    page = _get_page()
    if not page:
        return False
    if "youtube" not in (page.url or "").lower():
        return False
    selectors = [
        "ytd-toggle-button-renderer:nth-of-type(1) button",
        "ytd-segmented-like-dislike-button-renderer button[aria-label*='like']",
        "button[aria-label*='like this video']",
    ]
    for sel in selectors:
        try:
            el = page.query_selector(sel)
            if el:
                el.click(timeout=2000)
                logging.info("[DOM ACTIONS] Liked video via DOM")
                return True
        except Exception:
            continue
    return False


def whatsapp_send_message_dom(contact: str, message: str) -> bool:
    """Select a WhatsApp Web contact and send a message via DOM."""
    page = _get_page()
    if not page:
        return False
    if "web.whatsapp.com" not in (page.url or "").lower():
        return False
    try:
        sel = f'span[title="{contact}"]'
        chat = page.query_selector(sel)
        if not chat:
            logging.warning(f"[DOM ACTIONS] WhatsApp contact not found: {contact}")
            return False
        chat.click(timeout=3000)
        page.wait_for_timeout(500)

        input_box = page.query_selector("div[contenteditable='true'][data-tab]")
        if not input_box:
            logging.warning("[DOM ACTIONS] WhatsApp input box not found")
            return False
        input_box.click(timeout=2000)
        input_box.type(message, delay=30)
        page.keyboard.press("Enter")
        logging.info("[DOM ACTIONS] WhatsApp message sent via DOM")
        return True
    except Exception as e:
        logging.debug(f"[DOM ACTIONS] whatsapp_send_message_dom failed: {e}")
        return False


def click_text_dom(target_text: str) -> bool:
    """Click an element containing the given text in the active page via DOM."""
    async def _aclick(target_text: str) -> bool:
        page = await _aget_page()
        if not page:
            return False
        try:
            # Try exact text first
            try:
                locator = page.get_by_text(target_text, exact=True)
                if locator and await locator.count() > 0:
                    await locator.first.click(timeout=3000)
                    logging.info(f"[DOM ACTIONS] Clicked text (exact): {target_text}")
                    return True
            except Exception:
                pass

            # Fallback: partial text match
            try:
                locator = page.get_by_text(target_text, exact=False)
                if locator and await locator.count() > 0:
                    await locator.first.click(timeout=3000)
                    logging.info(f"[DOM ACTIONS] Clicked text (partial): {target_text}")
                    return True
            except Exception:
                pass

            # Last resort: query_selector with :text selector
            try:
                el = await page.query_selector(f":text('{target_text}')")
                if el:
                    await el.click(timeout=3000)
                    logging.info(f"[DOM ACTIONS] Clicked text via :text selector: {target_text}")
                    return True
            except Exception:
                pass

            logging.warning(f"[DOM ACTIONS] Text not found via DOM: {target_text}")
            return False
        except Exception as e:
            logging.debug(f"[DOM ACTIONS] click_text_dom failed: {e}")
            return False

    return bool(_run_async(_aclick, target_text))

