# Form Intelligence - Step-by-Step Workflow

## Quick Start

### Basic Workflow (3 Steps)

```
Step 1: Open form
  → "open chrome and search job application form"

Step 2: Trigger filling
  → "fill form"

Step 3: Provide information (first time only)
  → Answer questions when asked
  → Say "yes" to save for future
```

---

## Detailed Workflows

### Workflow 1: First-Time Form Filling

#### Step 1: Navigate to Form
```
Command: "open chrome and search indeed job application"
Result: Chrome opens, navigates to job application form
```

#### Step 2: Trigger Form Intelligence
```
Command: "fill form"
Result: FRIDAY detects form fields and starts processing
```

#### Step 3: Provide Email (First Time)
```
FRIDAY: "This form needs your email. What should I enter?"
You: "john.doe@example.com"
FRIDAY: "Should I remember this for future forms?"
You: "yes"
FRIDAY: "Filled email and saved for future"
```

#### Step 4: Provide Name (First Time)
```
FRIDAY: "This form needs your name. What should I enter?"
You: "John Doe"
FRIDAY: "Should I remember this for future forms?"
You: "yes"
FRIDAY: "Filled name and saved for future"
```

#### Step 5: Provide Phone (First Time)
```
FRIDAY: "This form needs your phone. What should I enter?"
You: "+1-555-123-4567"
FRIDAY: "Should I remember this for future forms?"
You: "yes"
FRIDAY: "Filled phone and saved for future"
```

#### Step 6: Complete
```
FRIDAY: "Filled 5 field(s) (0 auto-filled, 5 asked, 0 blocked)"
```

**Time taken:** ~2-3 minutes (first time)

---

### Workflow 2: Subsequent Form Filling (Auto-Fill)

#### Step 1: Navigate to New Form
```
Command: "open chrome and search contact form"
Result: Chrome opens, navigates to contact form
```

#### Step 2: Trigger Form Intelligence
```
Command: "fill form"
Result: FRIDAY detects form fields
```

#### Step 3: Auto-Fill (Instant)
```
FRIDAY: "Filled 3 field(s) (3 auto-filled, 0 asked, 0 blocked)"
```

**What happened:**
- ✅ Email → Auto-filled from profile
- ✅ Name → Auto-filled from profile
- ✅ Phone → Auto-filled from profile

**Time taken:** ~5 seconds

---

### Workflow 3: Mixed Scenario (Some Known, Some New)

#### Step 1: Navigate to Form
```
Command: "open chrome and search scholarship application"
Result: Chrome opens, navigates to scholarship form
```

#### Step 2: Trigger Form Intelligence
```
Command: "fill form"
Result: FRIDAY detects form fields
```

#### Step 3: Auto-Fill Known Fields
```
✅ Email → Auto-filled (from profile)
✅ Name → Auto-filled (from profile)
✅ Phone → Auto-filled (from profile)
```

#### Step 4: Ask for New Fields
```
FRIDAY: "This form needs your college. What should I enter?"
You: "MIT"
FRIDAY: "Should I remember this for future forms?"
You: "yes"
FRIDAY: "Filled college and saved for future"

FRIDAY: "This form needs your GPA. What should I enter?"
You: "3.8"
FRIDAY: "Should I remember this for future forms?"
You: "yes"
FRIDAY: "Filled GPA and saved for future"
```

#### Step 5: Complete
```
FRIDAY: "Filled 5 field(s) (3 auto-filled, 2 asked, 0 blocked)"
```

**Time saved:** ~1 minute (3 fields auto-filled)

---

### Workflow 4: Form with Blocked Fields

#### Step 1: Navigate to Login Form
```
Command: "open chrome and search login page"
Result: Chrome opens, navigates to login page
```

#### Step 2: Trigger Form Intelligence
```
Command: "fill form"
Result: FRIDAY detects form fields
```

#### Step 3: Process Fields
```
✅ Email → Auto-filled (from profile)
⚠️ Password → Skipped (blocked for security)
```

#### Step 4: Complete
```
FRIDAY: "Filled 1 field(s) (1 auto-filled, 0 asked, 1 blocked)"
FRIDAY: "For security reasons, I won't fill this field automatically."
```

**Security:** Password field left empty for manual entry

---

## Command Reference

### Primary Commands

| Command | When to Use | Result |
|---------|-------------|--------|
| `fill form` | When form is visible on screen | Fills all detected fields |
| `fill this form` | Same as above | Same as above |
| `auto fill` | Same as above | Same as above |
| `autofill` | Same as above | Same as above |

### When to Use

✅ **Use form intelligence for:**
- Job applications
- Contact forms
- Registration forms
- Survey forms
- Newsletter signups
- Any repetitive form filling

❌ **Don't use for:**
- Login forms (passwords blocked)
- Banking forms (sensitive data)
- Medical forms (sensitive data)
- One-time forms (not worth saving)

---

## Step-by-Step: Complete Example

### Scenario: Job Application Form

```
┌─────────────────────────────────────────────────┐
│ STEP 1: Open Form                                │
├─────────────────────────────────────────────────┤
│ You: "open chrome and search indeed job app"    │
│ Friday: Opens Chrome, navigates to form          │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│ STEP 2: Trigger Form Intelligence               │
├─────────────────────────────────────────────────┤
│ You: "fill form"                                 │
│ Friday: "Detecting form fields..."              │
│ Friday: Found 6 fields:                         │
│         - Email                                  │
│         - Name                                   │
│         - Phone                                  │
│         - Address                                │
│         - Resume                                 │
│         - Cover Letter                           │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│ STEP 3: Auto-Fill Known Fields                  │
├─────────────────────────────────────────────────┤
│ ✅ Email → Auto-filled (john.doe@example.com)    │
│ ✅ Name → Auto-filled (John Doe)                │
│ ✅ Phone → Auto-filled (+1-555-123-4567)        │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│ STEP 4: Ask for New Fields                      │
├─────────────────────────────────────────────────┤
│ Friday: "This form needs your address.          │
│          What should I enter?"                  │
│ You: "123 Main St, New York, NY 10001"          │
│ Friday: "Should I remember this for future?"    │
│ You: "yes"                                       │
│ Friday: "Filled address and saved for future"   │
│                                                  │
│ Friday: "This form needs your resume.           │
│          What should I enter?"                   │
│ You: "C:\Users\John\Documents\resume.pdf"       │
│ Friday: "Should I remember this for future?"    │
│ You: "yes"                                       │
│ Friday: "Filled resume and saved for future"    │
│                                                  │
│ Friday: "This form needs your cover letter.      │
│          What should I enter?"                   │
│ You: "I am writing to apply..."                 │
│ Friday: "Should I remember this for future?"    │
│ You: "no" (cover letter is specific per job)    │
│ Friday: "Filled cover letter"                   │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│ STEP 5: Complete                                │
├─────────────────────────────────────────────────┤
│ Friday: "Filled 6 field(s)                       │
│          (3 auto-filled, 3 asked, 0 blocked)"   │
│                                                  │
│ ✅ Email → Auto-filled                          │
│ ✅ Name → Auto-filled                           │
│ ✅ Phone → Auto-filled                          │
│ ✅ Address → Filled and saved                   │
│ ✅ Resume → Filled and saved                    │
│ ✅ Cover Letter → Filled (not saved)           │
└─────────────────────────────────────────────────┘
```

**Total time:** ~3 minutes (first time)
**Next time:** ~5 seconds (all fields auto-filled)

---

## Workflow Tips

### Tip 1: Start with Common Fields
Fill these first for maximum benefit:
1. Email
2. Name
3. Phone
4. Address

### Tip 2: Review Before Submitting
Always review auto-filled forms before submitting.

### Tip 3: Update Profile Regularly
Keep your profile current:
- Change email? Update profile
- New phone number? Update profile
- Moved? Update address

### Tip 4: Use for Repetitive Forms
Best for:
- Multiple job applications
- Multiple contact forms
- Newsletter signups
- Event registrations

### Tip 5: Manual Entry for Sensitive Forms
Always manually fill:
- Banking forms
- Medical forms
- Government forms
- Tax forms

---

## Troubleshooting Workflow

### Issue: "No form fields detected"

**Workflow to fix:**
1. Wait 2-3 seconds for form to load
2. Scroll to form if needed
3. Try command again: `fill form`
4. If still fails, form may use custom JavaScript

### Issue: Field not auto-filling

**Workflow to fix:**
1. Check if field is in profile: `~/.friday_profile.json`
2. If not, provide value once (will be saved)
3. If yes, field name may not match (provide value again)

### Issue: Wrong value filled

**Workflow to fix:**
1. Manually correct the field
2. Update profile: Edit `~/.friday_profile.json`
3. Or provide correct value when asked again

---

## Quick Reference Card

```
┌─────────────────────────────────────────────┐
│ FORM INTELLIGENCE QUICK REFERENCE           │
├─────────────────────────────────────────────┤
│                                             │
│ COMMANDS:                                   │
│   • fill form                               │
│   • fill this form                          │
│   • auto fill                               │
│                                             │
│ WORKFLOW:                                   │
│   1. Open form                              │
│   2. Say "fill form"                        │
│   3. Answer questions (first time)           │
│   4. Done! (auto-fills next time)           │
│                                             │
│ SAVED:                                      │
│   ✅ Email, Name, Phone, Address            │
│   ✅ Company, College, LinkedIn             │
│                                             │
│ BLOCKED:                                    │
│   ❌ Passwords, OTPs, Banking              │
│                                             │
│ PROFILE:                                    │
│   ~/.friday_profile.json                    │
│                                             │
└─────────────────────────────────────────────┘
```

---

*For detailed information, see `FORM_INTELLIGENCE_GUIDE.md`*

