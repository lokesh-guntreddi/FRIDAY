# System-Level AI Assistant Design

## Design Philosophy

This is a **complete redesign** from a decorative orb to a **system-level AI assistant** that feels like an OS-integrated intelligence (Friday/Jarvis/ChatGPT Voice quality).

### Core Principles

1. **Context-Aware, Not Fixed**: The assistant positions itself intelligently near interaction points, not locked to corners
2. **Minimal Presence**: Almost invisible when idle, clear when needed
3. **Text-First Communication**: Explicit textual feedback ("Thinking...", "Processing...") over abstract animations
4. **System-Like, Not App-Like**: Feels like OS-level intelligence, not a chat widget

---

## Visual Form

### Primary Shape: Soft Pill/Capsule

- **Idle**: 8px wide × 32px tall (thin line, almost invisible)
- **Active**: 120px wide × 32px tall (expanded capsule)
- **Input**: 320px wide × 32px tall (command bar)

**Rationale**: 
- No circular orb (too decorative)
- Pill shape is minimal, modern, system-like
- Width morphs based on state (intelligent adaptation)
- Consistent height maintains visual stability

### Visual Weight

- **Idle**: 15% opacity, minimal border
- **Active States**: 70-80% opacity with subtle color tinting
- **No heavy glows or shadows**: Prefer opacity and blur over visual weight

---

## Positioning & Movement

### Context-Aware Positioning

1. **Initial Position**: Near cursor location or intelligent default (bottom-center)
2. **Gentle Drift**: When idle, micro-movements (max 2px every 3 seconds)
3. **No Edge Snapping**: Never harshly snaps to corners or edges
4. **Slow Repositioning**: 1.2s duration for any position change

**Rationale**: 
- Feels alive and context-aware, not trapped
- Movement is slow and intentional (never distracting)
- User can drag manually if needed

### Motion Timing

```typescript
IDLE_DRIFT: 8s          // Very slow drift
STATE_TRANSITION: 0.6s  // Smooth state changes
POSITION_MOVE: 1.2s     // Slow repositioning
```

**Easing**: `[0.4, 0, 0.2, 1]` - Organic, confident motion

---

## State-Based Behavior

### 1. Idle State

- **Visual**: 8px wide capsule, 15% opacity
- **Motion**: Gentle micro-drift (2px every 3s)
- **Presence**: Almost invisible, "there if needed"
- **Rationale**: Doesn't compete with user content

### 2. Listening State

- **Visual**: 120px capsule, 70% opacity, blue tint
- **Feedback**: Minimal energy line (24-40px width, 2px height)
- **Motion**: Calm pulsing (1.5s cycle)
- **Rationale**: Indicates attention, not urgency

### 3. Processing / Thinking

- **Visual**: 120px capsule, 80% opacity, purple tint
- **Feedback**: **Explicit text** - "Thinking…", "Processing…", "Analyzing…"
- **Text Animation**: Cycles every 2s with fade transition
- **Rationale**: Text communicates intelligence, not loading spinners

### 4. Speaking / Responding

- **Visual**: 120px capsule, 75% opacity, green tint
- **Feedback**: Energy line synced to TTS (inertia + decay)
- **Motion**: Smooth, conversational (no jitter)
- **Rationale**: Feels human, not mechanical

---

## Communication System

### Floating Messages

**Design**: Text blocks above assistant, not chat bubbles

- **Commands**: Blue-tinted, appear when user speaks
- **Responses**: Green-tinted, appear when assistant responds
- **Position**: Contextual to assistant position
- **Dissolve**: Fade upward after 4-6 seconds
- **Typography**: System font, 12px, 400 weight, 0.3px letter spacing

**Rationale**: 
- Not a chat app UI
- Contextual to assistant location
- Ephemeral (dissolves naturally)
- Clean, readable, calm

### Processing Text

**Explicit Feedback**: "Thinking…", "Processing…", "Analyzing…"

- Cycles through variations every 2 seconds
- Fade transition between texts
- Positioned above assistant
- Purple tint (matches processing state)

**Rationale**: 
- ChatGPT/Gemini use explicit text feedback
- Communicates intelligence, not waiting
- More informative than abstract animations

---

## Interaction Model

### Click to Expand

1. **Click Assistant**: Expands to 320px command bar
2. **Input Style**: Minimal system command bar (not chat box)
3. **Position**: Inline with assistant (smooth morph)
4. **Dismiss**: ESC or click-away
5. **Return**: Smoothly collapses back to presence

**Rationale**: 
- Feels like system command, not chat
- Smooth morphing (layoutId) feels magical
- Non-intrusive

---

## Motion Discipline

### Principles

1. **No Hard Cuts**: All transitions use 0.6s+ duration
2. **Prefer Opacity/Blur**: Over scale or position jumps
3. **Slow & Confident**: If animation is noticeable, reduce it
4. **Intentional Motion**: Every animation has purpose

### Timing Values

```typescript
IDLE_DRIFT: 8s          // Very slow, almost imperceptible
STATE_TRANSITION: 0.6s   // Smooth crossfades
TEXT_APPEAR: 0.4s        // Quick but smooth
TEXT_DISSOLVE: 0.5s      // Gentle fade
POSITION_MOVE: 1.2s      // Slow repositioning
INPUT_EXPAND: 0.35s      // Quick but smooth
```

### Easing Curves

```typescript
ORGANIC: [0.4, 0, 0.2, 1]      // Natural motion
CONFIDENT: [0.33, 1, 0.68, 1]  // Patient, confident
GENTLE: [0.4, 0, 0.2, 1]       // Gentle transitions
```

---

## Typography

### System Font Stack

```css
font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
font-weight: 400;        /* Light weight */
letter-spacing: 0.3px;    /* Slight spacing */
font-size: 12px;         /* Readable but minimal */
```

**Rationale**: 
- System fonts feel native
- Light weight = calm, not heavy
- Letter spacing = elegance
- Small size = minimal presence

---

## Color System

### State-Based Tinting

- **Idle**: White/gray (minimal)
- **Listening**: Blue (`rgba(59, 130, 246, ...)`)
- **Processing**: Purple (`rgba(139, 92, 246, ...)`)
- **Speaking**: Green (`rgba(34, 197, 94, ...)`)

**Rationale**: 
- Subtle color coding (not loud)
- Matches semantic meaning
- Low saturation = calm

---

## Technical Implementation

### Key Components

1. **AssistantPresence**: Main pill/capsule shape
2. **ProcessingText**: Explicit text feedback
3. **EnergyLine**: Minimal waveform (not full bars)
4. **FloatingMessages**: Command/response display
5. **CommandInput**: System command bar

### Positioning System

- Uses `useMotionValue` + `useSpring` for smooth physics
- Context-aware initial positioning (cursor-based)
- Gentle drift when idle
- Manual drag support

### Animation System

- Framer Motion `layoutId` for morphing
- `AnimatePresence` for mount/unmount
- Custom timing constants
- Organic easing curves

---

## UX Rationale Summary

### Why Pill, Not Orb?

- **Orb**: Decorative, fixed, feels like a widget
- **Pill**: Minimal, adaptive, feels like system intelligence

### Why Text Feedback?

- **Spinners**: Feel like loading, not thinking
- **Text**: Communicates intelligence and reasoning

### Why Context-Aware Positioning?

- **Fixed Corners**: Feels trapped, decorative
- **Context-Aware**: Feels intelligent, helpful

### Why Minimal Presence?

- **High Opacity**: Competes with user content
- **Low Opacity**: Present but non-intrusive

### Why Slow Motion?

- **Fast Motion**: Feels urgent, distracting
- **Slow Motion**: Feels calm, confident, intelligent

---

## Result

A **system-level AI assistant** that:
- Feels like OS-integrated intelligence
- Never competes with user content
- Communicates clearly through text
- Moves intentionally and contextually
- Maintains extremely high UI/UX quality

This is **not a decorative widget** - it's an **intelligent system presence**.

