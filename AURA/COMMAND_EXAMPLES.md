# FRIDAY Command Examples (Before Multi-Agent Integration)

This document lists all the command examples that worked in the original FRIDAY system before the multi-agent architecture was added.

## 📚 Knowledge / General Questions

- `what is python`
- `who is the president of india`
- `explain quantum computing`
- `what is the capital of france`
- `define machine learning`

## 🚀 App Launch

- `open notepad`
- `open chrome`
- `open calculator`
- `open paint`
- `open word`
- `open excel`
- `open powerpoint`

## 🌐 Browser / Web Search

- `open chrome`
- `open chrome and search github`
- `search python tutorial`
- `open chrome and search youtube`
- `search youtube songs`
- `open youtube.com`

## 📺 YouTube Controls

### Playback Control

- `play` (resume current video)
- `play the video` (resume current)
- `play first video` (from search results)
- `play second video`
- `play third video`
- `play 1st video`
- `play 2nd video`
- `pause`
- `resume`
- `replay`
- `next video`
- `play next video`
- `previous video`
- `play previous video`
- `fast forward`
- `fast forward 10 seconds`
- `fast forward 30 seconds`
- `rewind`
- `rewind 10 seconds`
- `rewind 30 seconds`

### Audio Control

- `increase volume`
- `decrease volume`
- `set volume to 50%`
- `set volume to 20 percent`
- `volume to 75`
- `max volume`
- `mute`
- `mute video`
- `silent mode`

### Screen & Player Modes

- `fullscreen`
- `go fullscreen`
- `exit fullscreen`
- `theater mode`
- `picture in picture`
- `pip`
- `mini player`

### Playback Settings

- `increase speed`
- `decrease speed`
- `set speed to 1.5x`
- `play at 2x speed`
- `reset speed`

### YouTube Navigation

- `search youtube for telugu songs`
- `open comments`
- `scroll comments`
- `scroll to top`
- `like video`
- `like this video`
- `dislike video`

## 📁 File Operations

- `create a folder called projects`
- `create folder documents`
- `create file notes.txt in projects`
- `open folder projects`
- `open the folder called documents`
- `open file notes.txt`
- `delete file notes.txt`
- `delete folder projects`

## ⌨️ Keyboard Shortcuts

- `enter` (press Enter key)
- `press enter`
- `copy`
- `paste`
- `cut`
- `undo`
- `redo`
- `select all`
- `minimize all`
- `minimize`
- `maximize`
- `new tab`
- `close tab`
- `save`
- `open`
- `new`

## ✍️ Write / Type Commands

### Direct Typing (type exactly what user says)

- `type hello world`
- `type lokesh is good boy`
- `type my name is friday`

### LLM-Generated Content (write uses LLM first)

- `write a poem`
- `write a quote`
- `write hello` (LLM generates response, then types it)
- `write something inspirational`
- `write 10 qoutes in quotes.txt in projects`
- `write a poem in notes.txt in projects`

### Enter Commands

- `enter` (press Enter key - shortcut)
- `enter hello` (type "hello" then press Enter)

## 👆 Click Commands (Vision-Based)

- `click submit`
- `click submit button`
- `click login`
- `click the save button`
- `click venkat`
- `click send`
- `click cse all years`

## 👁️ Vision / Screen Analysis

- `analyze screen`
- `what's on screen`
- `what do you see`
- `analyze the screen and suggest actions`

## 💬 WhatsApp

- `open whatsapp`
- `open whatsapp web`

## 📧 Gmail

- `open gmail`
- `open mail`

## 🔄 Context Persistence (YouTube)

When YouTube is active, these commands work without saying "youtube" again:

- `play` (assumes YouTube)
- `pause` (assumes YouTube)
- `next video` (assumes YouTube)
- `increase volume` (assumes YouTube)
- `fullscreen` (assumes YouTube)

## 📝 Notes

1. **Enter Key**: `enter` alone presses Enter key. `enter X` types X.

2. **Type vs Write**:

   - `type X` = direct typing (types exactly X)
   - `write X` = LLM generates content based on X, then types it

3. **YouTube Context**: Once YouTube is active, commands like "play", "pause", "next" automatically work on YouTube without needing to say "youtube" again.

4. **Click Commands**: Require GEMINI_API_KEY for vision model. Click uses smart_click engine (DOM → UIA → Vision).

5. **Browser Search**:
   - URLs (like "github.com") → navigates directly
   - "youtube" → navigates to YouTube
   - "youtube songs" → navigates to YouTube then searches "songs"
   - Other queries → Chrome search

## 📝 Form Intelligence Commands

### Form Filling

- `fill form` - Fill all detected form fields intelligently
- `fill this form` - Same as "fill form"
- `auto fill` - Same as "fill form"
- `autofill` - Same as "fill form"

### Examples

- `Friday fill form` - Fills form using saved profile data
- `Friday auto fill` - Fills form, asks for new fields once

### Workflow Example

1. Open a form in browser: `open chrome and search job application`
2. Trigger form filling: `fill form`
3. FRIDAY detects fields and:
   - Auto-fills known fields (email, name, phone)
   - Asks for new fields once
   - Saves new fields for future use
   - Skips blocked fields (passwords, OTPs)

### What Gets Saved

- ✅ Name, email, phone, address
- ✅ Company, college, LinkedIn URL
- ❌ Passwords, OTPs, banking info (never stored)

**See `FORM_INTELLIGENCE_GUIDE.md` for detailed workflow and examples.**

## 🎯 All Commands Still Work!

**Important**: After the multi-agent integration, ALL these commands still work exactly the same way. The multi-agent system is a wrapper that adds:

- Better context tracking
- Multi-step planning
- Improved verification
- Persistent memory

But all original functionality is preserved and backward compatible.
