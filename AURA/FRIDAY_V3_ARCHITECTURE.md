# FRIDAY v3 Architecture - Perplexity-Style Multi-Agent System

## 🎯 Overview

FRIDAY v3 is a **wrapper-based** multi-agent architecture that adds Perplexity-style intelligence **without replacing or breaking** any existing functionality.

## 🔒 Core Principle

**Backward compatibility > Intelligence**

All existing commands work exactly as before. Features only ADD, WRAP, and EXTEND.

## 🏗️ Architecture Layers

```
┌─────────────────────────────────────────┐
│   User Input (Voice/Text)              │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│   Intent Extraction (UNCHANGED)         │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│   CommanderAgent (WRAPPER LAYER)        │
│   ├─ Safety Check                       │
│   ├─ Simulation (if needed)             │
│   ├─ Decision Fusion                    │
│   ├─ Goal Planning (if multi-step)      │
│   ├─ Alias Resolution                   │
│   └─ Execute via run_agent_legacy()    │ ← EXISTING CODE
│   ├─ Verification                       │
│   ├─ Recovery (if needed)               │
│   ├─ Context Update                     │
│   └─ Memory Storage                     │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│   Response to User                      │
└─────────────────────────────────────────┘
```

## 📦 Feature Modules (`features/`)

### 1. Global Context Memory
**Purpose**: Track user activity across ALL apps

**Tracks**:
- `active_app`: Currently active application
- `active_window`: Active window title
- `active_tab`: Active browser tab
- `active_contact`: Active WhatsApp contact, etc.
- `active_mode`: Watching, typing, browsing
- `last_action`: Last action performed
- `last_target`: Last target clicked/acted upon

**Rules**:
- Existing commands **READ ONLY**
- Feature modules **WRITE**
- Auto-updates via window focus changes

### 2. Task Continuation & Resume
**Purpose**: Resume unfinished tasks automatically

**Features**:
- Tracks goal and current step index
- Resumes when app/context becomes valid
- Never restarts completed steps
- Background monitoring

### 3. Goal-Based Execution (Planner)
**Purpose**: Convert goals into step lists

**Example**:
- Input: "send a message to John"
- Output: `["open whatsapp", "click john", "type hello", "click send"]`

**Rules**:
- **DOES NOT execute** - only plans
- Single-step commands bypass planner
- Existing commands work unchanged

### 4. Verification System
**Purpose**: Verify every action after execution

**Checks**:
- UI text changed
- Focus changed
- Window changed
- Expected element appeared

**On Failure**:
- Retry once
- Escalate to recovery
- Never crash

### 5. Recovery System
**Purpose**: Automatically switch strategy on failure

**Example Flow**:
1. Vision click fails
2. Try UI Automation
3. Try keyboard shortcut
4. Ask user (if all fail)

**Rules**:
- Automatic
- Bounded (max 3 attempts)
- Logged

### 6. Background Event Watchers
**Purpose**: Passive intelligence monitoring

**Watches**:
- App open/close
- Window focus changes
- File creation/downloads
- App crashes

**Rules**:
- Background threads
- Never block commands
- Silent context updates

### 7. Simulation Mode
**Purpose**: Preview actions before executing

**Example**:
```
I will:
1. Open WhatsApp
2. Select John
3. Type message
4. Click send
Proceed?
```

**Rules**:
- Optional for normal actions
- Mandatory for destructive actions

### 8. Safety & Permission Layer
**Purpose**: Prevent dangerous automation

**Requires Confirmation**:
- File deletion
- Terminal commands
- Sending to unknown contacts
- Bulk actions

### 9. Self-Learning Memory
**Purpose**: FRIDAY improves over time

**Stores**:
- Contact aliases
- User corrections
- Preferred apps
- Successful workflows
- Failed click areas

**Storage**:
- JSON file (`.friday_learning.json`)
- Non-blocking
- Optional (system works without it)

### 10. Multi-Modal Decision Fusion
**Purpose**: Combine signals to reduce questions

**Signals Combined**:
- Voice intent
- Vision data
- Context state
- Memory

**Example**:
- Voice: "send"
- Vision: Send button visible
- Context: WhatsApp + contact active
- → Execute immediately (high confidence)

## 🔄 Execution Flow (Detailed)

### Step-by-Step for "click venkat"

1. **Intent Extraction** (UNCHANGED)
   - `{"type": "click", "target": "venkat"}`

2. **CommanderAgent.execute()** (WRAPPER)
   
   a. **Safety Check** (v3)
      - Check if action requires confirmation
      - Log if needed
   
   b. **Decision Fusion** (v3)
      - Combine signals: voice + context + memory
      - Calculate confidence: 0.8
      - Decision: "execute" (high confidence)
   
   c. **Alias Resolution** (v3)
      - Check learning memory: "venkat" → "Venkat CSE 03"
      - Update intent.target if alias found
   
   d. **Execute** (EXISTING CODE)
      - Call `run_agent_legacy("click venkat", intent)`
      - Existing click_element() function executes
      - Uses smart_click() → DOM → UIA → Vision
   
   e. **Verification** (v3)
      - Check window changed? Focus changed?
      - Log result
   
   f. **Recovery** (v3, if needed)
      - If verification fails, try alternative method
      - Vision → UIA → Keyboard
   
   g. **Context Update** (v3)
      - Update global_context.active_contact = "venkat"
      - Record action in history
   
   h. **Memory Storage** (v3)
      - Store "venkat" as contact
      - Store successful workflow
      - Non-blocking

3. **Response**
   - Return: "Clicked venkat"

## ✅ Safety Guarantees

1. **All existing commands work unchanged**
   - 100+ commands tested and working
   - Zero breaking changes

2. **Graceful degradation**
   - If any feature fails → skip it
   - Always execute via existing code
   - Never crash

3. **Non-blocking features**
   - Memory storage failures ignored
   - Background watchers don't block
   - Recovery is optional

4. **Fallback safety**
   - If CommanderAgent fails → `run_agent_legacy()` directly
   - If any feature fails → log and continue
   - Stability > intelligence

## 📊 Logging

All features log with prefixes:
- `[COMMANDER]` - Orchestration
- `[CONTEXT]` - Context updates
- `[GOAL]` - Goal planning
- `[VERIFY]` - Verification
- `[RECOVERY]` - Recovery attempts
- `[WATCHERS]` - Background monitoring
- `[SIMULATION]` - Action preview
- `[SAFETY]` - Safety checks
- `[LEARNING]` - Memory storage
- `[FUSION]` - Decision fusion

**Existing logs remain unchanged.**

## 🎯 Benefits

1. **Context-Aware**: Follow-up commands work across all apps
2. **Goal-Based**: Multi-step commands work reliably
3. **Self-Verifying**: Actions verified automatically
4. **Self-Recovering**: Failures trigger recovery
5. **Background Intelligence**: Passive monitoring
6. **Learning**: Improves over time
7. **Safe**: Confirmation for risky actions
8. **Debugged**: Comprehensive logging

## 🚀 Example Commands

### Existing (All Still Work)
- `open chrome`
- `click venkat`
- `play first video`
- `write a poem`
- All 100+ existing commands

### Enhanced (New Capabilities)
- `open chrome and search github` (multi-step)
- `send a message to John` (goal-based)
- `click send` (context-aware: knows you're in WhatsApp)
- Follow-up: `click him` (remembers "him" = last contact)

## 🛡️ Final Safety Rule

**If there is ANY DOUBT that a feature might break existing behavior:**
→ **DO NOT APPLY THE FEATURE FOR THAT COMMAND**

**Stability > Intelligence**

