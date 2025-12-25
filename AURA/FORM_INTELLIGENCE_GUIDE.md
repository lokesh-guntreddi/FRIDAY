# Form Intelligence - User Guide

## Overview

FRIDAY's Form Intelligence feature automatically fills forms using your saved profile data. It asks you once per field, then remembers it for future forms.

## 🎯 Key Features

- **Auto-fill known fields** - If FRIDAY knows your email, name, etc., it fills automatically
- **Ask once, remember forever** - New fields are asked once, then saved for future use
- **Security-first** - Never stores passwords, OTPs, or banking information
- **Smart detection** - Uses DOM (browser) or UIA (desktop apps) for accurate field detection
- **OCR fallback** - Only uses OCR as last resort, with preview and confirmation

---

## 📋 Step-by-Step Workflow

### Scenario 1: First Time Using Form Intelligence

#### Step 1: Open a Form
```
You: "open chrome and search job application form"
Friday: Opens Chrome and navigates to form
```

#### Step 2: Trigger Form Filling
```
You: "fill form"
Friday: "I detected these form fields:
        - Email
        - Name
        - Phone
        - Address
        - Company
        
        This form needs your email. What should I enter?"
```

#### Step 3: Provide Information
```
You: "john.doe@example.com"
Friday: "Should I remember this for future forms?"
You: "yes"
Friday: "Filled email and saved for future"
```

#### Step 4: Continue Filling
```
Friday: "This form needs your name. What should I enter?"
You: "John Doe"
Friday: "Should I remember this for future forms?"
You: "yes"
Friday: "Filled name and saved for future"
```

#### Step 5: Auto-fill Known Fields
```
Friday: "This form needs your phone. What should I enter?"
You: "+1-555-123-4567"
Friday: "Should I remember this for future forms?"
You: "yes"
Friday: "Filled phone and saved for future"
```

#### Step 6: Complete Form
```
Friday: "Filled 5 field(s) (0 auto-filled, 5 asked, 0 blocked)"
```

---

### Scenario 2: Using Saved Profile Data

#### Step 1: Open Another Form
```
You: "open chrome and search contact form"
Friday: Opens Chrome and navigates to form
```

#### Step 2: Trigger Form Filling
```
You: "fill form"
Friday: "Filled 3 field(s) (3 auto-filled, 0 asked, 0 blocked)"
```

**What happened:**
- Email field → Auto-filled from profile
- Name field → Auto-filled from profile
- Phone field → Auto-filled from profile
- Address field → Asked (not in profile yet)
- Company field → Asked (not in profile yet)

---

### Scenario 3: Form with Blocked Fields

#### Step 1: Open Login Form
```
You: "open chrome and search login page"
Friday: Opens Chrome and navigates to login page
```

#### Step 2: Trigger Form Filling
```
You: "fill form"
Friday: "Filled 1 field(s) (1 auto-filled, 0 asked, 1 blocked)"
```

**What happened:**
- Email field → Auto-filled from profile ✅
- Password field → Skipped (blocked for security) ⚠️

**Message shown:**
```
"For security reasons, I won't fill this field automatically."
```

---

## 🎤 Voice Commands

### Primary Commands

| Command | Description |
|---------|-------------|
| `"fill form"` | Fill all detected form fields intelligently |
| `"fill this form"` | Same as "fill form" |
| `"auto fill"` | Same as "fill form" |
| `"autofill"` | Same as "fill form" |

### Profile Management (Future Enhancement)

| Command | Description | Status |
|---------|-------------|--------|
| `"show my profile"` | Display saved profile fields | TODO |
| `"update my email"` | Update email in profile | TODO |
| `"delete my profile"` | Clear all profile data | TODO |

---

## 📝 Example Workflows

### Workflow 1: Job Application Form

```
1. You: "open chrome and search indeed job application"
   Friday: Opens Chrome, navigates to job application form

2. You: "fill form"
   Friday: Detects fields: email, name, phone, address, resume, cover letter
   
3. Friday: "This form needs your email. What should I enter?"
   You: "john.doe@example.com"
   Friday: "Should I remember this for future forms?"
   You: "yes"
   Friday: "Filled email and saved for future"
   
4. Friday: "This form needs your name. What should I enter?"
   You: "John Doe"
   Friday: "Should I remember this for future forms?"
   You: "yes"
   Friday: "Filled name and saved for future"
   
5. Friday: "This form needs your phone. What should I enter?"
   You: "+1-555-123-4567"
   Friday: "Should I remember this for future forms?"
   You: "yes"
   Friday: "Filled phone and saved for future"
   
6. Friday: "This form needs your address. What should I enter?"
   You: "123 Main St, New York, NY 10001"
   Friday: "Should I remember this for future forms?"
   You: "yes"
   Friday: "Filled address and saved for future"
   
7. Friday: "This form needs your resume. What should I enter?"
   You: "C:\Users\John\Documents\resume.pdf"
   Friday: "Should I remember this for future forms?"
   You: "yes"
   Friday: "Filled resume and saved for future"
   
8. Friday: "Filled 5 field(s) (0 auto-filled, 5 asked, 0 blocked)"
```

**Next time you fill a form:**
- Email, name, phone, address → Auto-filled ✅
- Resume path → Auto-filled ✅
- Only new fields → Asked

---

### Workflow 2: Contact Form (Quick Fill)

```
1. You: "open chrome and search contact us page"
   Friday: Opens Chrome, navigates to contact form

2. You: "fill form"
   Friday: "Filled 3 field(s) (3 auto-filled, 0 asked, 0 blocked)"
   
   ✅ Email → Auto-filled
   ✅ Name → Auto-filled
   ✅ Phone → Auto-filled
   
   (All fields were already in profile)
```

---

### Workflow 3: Desktop Application Form

```
1. You: "open notepad"
   Friday: Opens Notepad

2. You: "fill form"
   Friday: Uses UIA to detect form fields
   Friday: "Filled 2 field(s) (2 auto-filled, 0 asked, 0 blocked)"
```

---

## 🔒 Security & Privacy

### What FRIDAY NEVER Stores

- ❌ Passwords
- ❌ OTPs / PINs
- ❌ Banking information
- ❌ Credit card details
- ❌ Social Security Numbers
- ❌ Medical information
- ❌ Aadhaar / PAN numbers

### What FRIDAY CAN Store

- ✅ Name, email, phone
- ✅ Address, city, state, zip
- ✅ Company, college, university
- ✅ LinkedIn, GitHub URLs
- ✅ Resume file paths
- ✅ Website URLs

### Profile Storage Location

- **File:** `~/.friday_profile.json`
- **Format:** Human-readable JSON
- **Location:** Your home directory
- **Access:** You can edit or delete this file anytime

---

## 🛠️ Technical Details

### Detection Methods (Priority Order)

1. **DOM Detection (Browser)** - 90% of use cases
   - Extracts fields from HTML
   - Most accurate method
   - No OCR needed

2. **UIA Detection (Desktop Apps)** - Secondary
   - Uses Windows UI Automation
   - Works for desktop applications
   - No OCR needed

3. **OCR Fallback** - Last resort only
   - Only when DOM/UIA unavailable
   - Always shows preview
   - Requires confirmation
   - Never auto-stores OCR data

### Field Resolution Logic

```
For each detected field:
  ├─ Field exists in profile?
  │   ├─ YES → Auto-fill ✅
  │   └─ NO → Ask user once
  │       ├─ User provides value
  │       ├─ Ask permission to store
  │       ├─ If YES → Store for future
  │       └─ Fill field
  └─ Field is blocked?
      └─ YES → Skip with message ⚠️
```

---

## 📊 Logging

FRIDAY logs all form filling activities:

```
[FORM INTELLIGENCE] Field: email, Source: DOM, Auto-filled: Yes, Stored: No, Blocked: No, Validation: Success
[FORM INTELLIGENCE] Field: name, Source: DOM, Auto-filled: No, Stored: Yes, Blocked: No, Validation: Success
[FORM INTELLIGENCE] Field: password, Source: DOM, Auto-filled: No, Stored: No, Blocked: Yes, Validation: Skipped
```

**Note:** Actual user data values are NOT logged (only field names and metadata).

---

## 🐛 Troubleshooting

### Issue: "No form fields detected"

**Possible causes:**
- Form is not loaded yet
- Form uses custom JavaScript (not standard HTML)
- Form is in an iframe

**Solutions:**
- Wait a moment for form to load
- Try scrolling to form
- Use manual typing for custom forms

### Issue: "Failed to fill field"

**Possible causes:**
- Field is read-only
- Field requires special format
- Browser security restrictions

**Solutions:**
- Check if field is editable
- Verify field format requirements
- Try manual entry

### Issue: Field not auto-filling

**Possible causes:**
- Field not in profile yet
- Field name doesn't match profile key
- Field is blocked

**Solutions:**
- Provide value once (will be saved)
- Check profile file: `~/.friday_profile.json`
- Verify field is not blocked

---

## 📚 Advanced Usage

### Manual Profile Editing

You can manually edit your profile:

1. Open: `~/.friday_profile.json`
2. Edit JSON file:
```json
{
  "email": "john.doe@example.com",
  "name": "John Doe",
  "phone": "+1-555-123-4567",
  "address": "123 Main St, New York, NY 10001",
  "company": "Tech Corp",
  "college": "MIT"
}
```
3. Save file
4. FRIDAY will use updated values

### Clearing Profile

To clear all saved data:
1. Delete file: `~/.friday_profile.json`
2. Or edit file and remove all entries
3. FRIDAY will ask for values again

---

## 🎯 Best Practices

1. **Start with common fields** - Fill email, name, phone first
2. **Review before submitting** - Always review auto-filled forms
3. **Update profile regularly** - Keep your information current
4. **Use for repetitive forms** - Best for job applications, contact forms
5. **Don't use for sensitive forms** - Banking, medical forms should be filled manually

---

## 🔮 Future Enhancements

Planned features:
- [ ] Voice input for field values
- [ ] Interactive profile management commands
- [ ] Multi-profile support (work, personal)
- [ ] Form templates
- [ ] Field validation rules
- [ ] Integration with password managers

---

## 📞 Support

If you encounter issues:
1. Check logs for `[FORM INTELLIGENCE]` messages
2. Verify profile file exists and is valid JSON
3. Try manual form filling to isolate issue
4. Check that form fields are standard HTML inputs

---

## 📖 Quick Reference

| Action | Command |
|--------|---------|
| Fill form | `"fill form"` |
| Fill this form | `"fill this form"` |
| Auto fill | `"auto fill"` |
| Autofill | `"autofill"` |

**Profile Location:** `~/.friday_profile.json`

**Blocked Fields:** password, otp, bank, card, ssn, medical, etc.

**Allowed Fields:** name, email, phone, address, company, college, etc.

---

*Last updated: 2025-01-XX*

