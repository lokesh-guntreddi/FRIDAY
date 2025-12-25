# FRIDAY Multi-Agent Architecture

## 🎯 Design Philosophy

The multi-agent system is a **wrapper layer** that **never replaces** existing functionality. It only:
- Adds context awareness
- Adds verification
- Adds memory
- Adds planning for multi-step commands
- Observes and logs

## 🔄 Execution Flow

```
User Command
    ↓
Intent Extraction (UNCHANGED)
    ↓
CommanderAgent.execute() [WRAPPER]
    ↓
    ├─ Read Context (ContextAgent)
    ├─ Check if Planning Needed (PlannerAgent)
    ├─ Resolve Aliases (MemoryAgent)
    ├─ Execute via run_agent_legacy() [EXISTING CODE - UNCHANGED]
    ├─ Verify Result (VerificationAgent)
    ├─ Update Context (ContextAgent)
    └─ Store in Memory (MemoryAgent)
    ↓
Response Returned
```

## 🧩 Agent Responsibilities

### 1. CommanderAgent
- **Role**: Orchestrator/Wrapper
- **Does**: Routes to existing handlers, adds agent enhancements
- **Never**: Replaces existing command execution logic

### 2. ContextAgent
- **Role**: State Tracker
- **Tracks**: Active app, site, window, contact, last action
- **Enables**: Follow-up commands without repetition

### 3. PerceptionAgent
- **Role**: Eyes Only
- **Does**: Screenshots, OCR, element detection
- **Never**: Clicks or executes actions

### 4. ActionAgent
- **Role**: Wrapper for Actions
- **Does**: Wraps existing click/type/keyboard functions
- **Never**: Replaces existing implementations

### 5. VerificationAgent
- **Role**: Result Verifier
- **Does**: Checks if actions succeeded
- **On Failure**: Logs warning, doesn't crash

### 6. PlannerAgent
- **Role**: Multi-Step Planner
- **Does**: Breaks down complex commands into steps
- **Never**: Executes actions directly

### 7. MemoryAgent
- **Role**: Persistent Storage
- **Stores**: Contacts, aliases, corrections, preferences
- **Non-Blocking**: System works without it

## ✅ Safety Guarantees

1. **All existing commands work unchanged**
2. **Agent system can be disabled** - falls back to legacy
3. **No blocking logic** - agents observe, don't block
4. **Graceful degradation** - if agents fail, use existing code
5. **No circular dependencies** - agents wrap, don't import each other

## 🔒 Critical Rules

1. **Never modify existing handlers** in `agent.py`
2. **Never replace execution logic** - only wrap it
3. **Always fall back** to existing code on error
4. **Log, don't crash** - agents log failures, never raise
5. **Non-blocking memory** - memory storage failures are ignored

## 📊 Example Flow

### User says: "click venkat"

```
1. Intent extracted: {"type": "click", "target": "venkat"}
2. CommanderAgent.execute() called
3. ContextAgent: Read current context (app=chrome, site=whatsapp)
4. MemoryAgent: Resolve alias "venkat" → "Venkat CSE 03" (if exists)
5. Execute: run_agent_legacy("click venkat", intent) [EXISTING CODE]
6. VerificationAgent: Check if click succeeded (window changed?)
7. ContextAgent: Record action ("click", "venkat", success=True)
8. MemoryAgent: Store contact "venkat" if looks like name
9. Return response
```

### User says: "open chrome and search github"

```
1. Intent extracted: {"type": "browser", "steps": [...]}
2. CommanderAgent: Detects "and" → needs planning
3. PlannerAgent: Creates plan:
   - ["open_app", "chrome"]
   - ["navigate", "github"]
4. Execute plan steps via existing handlers
5. Update context after each step
6. Return combined result
```

## 🎯 Benefits

1. **Backward Compatible**: All existing commands work
2. **Context Aware**: Follow-up commands work across apps
3. **Self-Verifying**: Actions are verified automatically
4. **Multi-Step**: Complex commands are broken down
5. **Persistent**: Contacts and preferences are remembered
6. **Safe**: Never breaks existing functionality

## 🛡️ Error Handling

If ANY agent fails:
1. Log the error
2. Continue with existing code
3. Never crash or block execution
4. Return normal response

If CommanderAgent fails:
1. Log warning
2. Execute via `run_agent_legacy()` directly
3. Return response normally

## 📝 Logging

All agents log with `[AGENT_NAME]` prefix:
- `[COMMANDER]` - Orchestration decisions
- `[CONTEXT]` - Context updates
- `[ACTION]` - Action execution
- `[VERIFY]` - Verification results
- `[PLANNER]` - Planning decisions
- `[MEMORY]` - Memory operations

Existing logs remain unchanged.

## 🚀 Future Extensions

The wrapper architecture allows adding:
- Background agents (monitoring, notifications)
- Learning agents (improve over time)
- Coordination agents (multi-app workflows)
- Safety agents (dangerous action prevention)

Without breaking existing functionality.

