# Form Intelligence Module

Progressive, profile-based form filling with safety-first design.

## Features

- **Profile-Based Storage**: Stores reusable user data (name, email, etc.) locally
- **DOM-First Detection**: Uses browser DOM for 90% of form detection
- **UIA Fallback**: Windows UI Automation for desktop apps
- **OCR Last Resort**: Strict OCR with preview/confirm only
- **Ask-Once Pattern**: Asks user once per field, then remembers
- **Security-First**: Never stores passwords, OTPs, banking info

## Safety Rules

- ❌ Never auto-submit forms
- ❌ Never store sensitive data (passwords, OTPs, banking)
- ❌ Never guess fields using OCR when DOM/UIA exists
- ❌ Never overwrite user-typed input
- ✅ Always ask before storing new data
- ✅ Always verify filled fields
- ✅ Always show OCR preview before using

## Usage

### Basic Usage

```python
from form_intelligence import fill_form_intelligently

result = fill_form_intelligently(
    ask_user_callback=lambda field_name: input(f"Enter {field_name}: "),
    fill_callback=lambda field_key, value: fill_field(field_key, value),
    confirm_callback=lambda message: confirm(message)
)

print(result["message"])
```

### Profile Management

```python
from form_intelligence import get_profile_store

profile = get_profile_store()

# Store a field
profile.set("email", "user@example.com")

# Get a field
email = profile.get("email")

# Check if field exists
if profile.exists("name"):
    name = profile.get("name")
```

## Architecture

```
form_intelligence/
├── profile_store.py          # Safe local storage
├── browser_form_detection.py # DOM-based detection
├── desktop_form_detection.py # UIA-based detection
├── field_resolution.py       # Auto-fill logic
├── ocr_fallback.py          # OCR with preview
└── form_intelligence.py     # Master orchestrator
```

## Decision Tree

```
Is this a browser?
 ├─ YES → DOM form intelligence
 │        ├─ Field known → auto-fill
 │        ├─ Field unknown → ask once → fill → optional store
 │        └─ Field blocked → skip
 └─ NO
     ├─ UIA available → same logic
     └─ OCR → preview + confirm only
```

## Blocked Fields

The following fields are NEVER stored:
- password, passwd, pwd
- otp, pin
- aadhaar, aadhar, ssn, pan
- bank, card, credit_card, debit_card, cvv, cvc
- account_number, routing
- medical, health, insurance
- drivers_license

## Allowed Fields

Examples of allowed fields:
- name, first_name, last_name
- email, phone, mobile
- address, city, state, zip, country
- company, college, university
- linkedin_url, github_url, website

## Integration

The module is integrated into `agent.py` and can be triggered with commands like:
- "fill form"
- "fill this form"
- "auto fill"
- "autofill"

## Profile Storage

Profile data is stored in: `~/.friday_profile.json`

This file is:
- Human-readable (JSON)
- Editable by user
- Local only (no cloud sync)
- Never contains sensitive data

