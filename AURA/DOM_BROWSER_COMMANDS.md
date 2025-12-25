# DOM Browser Commands (CDP-based)

Prerequisites
- Launch Chrome via CDP script: `start-chrome-cdp.ps1` (already integrated with “open chrome”).
- Ensure `http://localhost:9222/json` responds (CDP active).

Chrome / Google Search
- “Open chrome and search <query>” (existing flow), then:
  - “Click first result” → clicks the first search result via DOM.

YouTube (DOM-first, falls back to keyboard/vision)
- “Open Chrome and search YouTube for <query>”
- “Play first video” → DOM click first video (then keyboard fallback).
- “Open comments” → DOM scroll to comments (then scroll fallback).
- “Like this video” → DOM like (then vision fallback).

WhatsApp Web (DOM)
- “Open whatsapp” (existing flow), then:
  - “Send message to <contact>: <text>” → selects contact via DOM and sends message.

Notes
- DOM is preferred; if DOM fails, safe fallbacks run (no blind clicks).
- Sensitive data is never stored or asked.
- If CDP is inactive, commands fall back to existing behavior or report inability.***

