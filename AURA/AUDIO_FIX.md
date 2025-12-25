# Audio Capture Glitch Fix

## Problem
After voice capture, there was a glitch where the microphone would pick up echo/feedback from TTS (text-to-speech) output, causing:
- False voice recognition triggers
- Poor audio quality
- Recognition of TTS output as commands
- Unstable listening state

## Root Causes
1. **TTS Echo**: After FRIDAY speaks, the microphone picks up the speaker output
2. **No Delay**: Voice recognition started immediately after TTS finished
3. **Insufficient Noise Filtering**: Ambient noise adjustment wasn't accounting for recent TTS
4. **Resource Conflicts**: Microphone not properly cleaned up between sessions

## Solutions Implemented

### 1. TTS Finish Tracking
- Added `_last_tts_time` to track when TTS finishes
- `notify_tts_finished()` called from speaker module when TTS completes
- `wait_after_tts()` function calculates appropriate wait time

### 2. Smart Delays
- **After TTS**: Waits 3 seconds if TTS just finished, 0.5s if recent (within 5s)
- **After Processing**: 1.5 second delay before listening again
- **After Errors**: 2 second delay to let system stabilize

### 3. Enhanced Noise Filtering
- **Double Ambient Adjustment**: Runs twice (0.8s + 0.5s) for better calibration
- **Dynamic Energy Threshold**: Increases threshold by 100 after recent TTS to avoid echo
- **Time-Based Adjustment**: Only increases threshold if TTS was within last 5 seconds

### 4. Better Resource Management
- **Global Microphone Instance**: Reuses microphone to avoid reinitialization issues
- **Proper Cleanup**: Resets microphone on errors to force fresh initialization
- **Error Recovery**: Waits 1 second after errors before retrying

### 5. Improved Error Handling
- **Graceful Degradation**: Errors don't crash the voice loop
- **Automatic Recovery**: Microphone recreated on errors
- **Better Logging**: More detailed error messages for debugging

## Code Changes

### `voice.py`
- Added `wait_after_tts()` function
- Added `notify_tts_finished()` function
- Enhanced `listen_command()` with better echo handling
- Improved error recovery
- Global microphone/recognizer instances

### `speaker.py`
- Calls `notify_tts_finished()` after TTS completes
- Ensures voice module knows when TTS is done

### `main.py`
- Added delays after TTS in voice loop
- Added delay after initial greeting
- Added delay after processing commands
- Added delay after errors

## How It Works

1. **TTS Finishes** → `notify_tts_finished()` called → `_last_tts_time` updated
2. **Next Listen** → `wait_after_tts()` checks time since TTS → waits if needed
3. **Ambient Adjustment** → Runs twice for better calibration
4. **Energy Threshold** → Increased if TTS was recent (to avoid echo)
5. **Listen** → Captures audio with proper filtering
6. **Reset** → Threshold reset to normal after capture

## Testing

To verify the fix works:
1. Say "Friday" + a command
2. Wait for FRIDAY to respond
3. Immediately after FRIDAY finishes speaking, say "Friday" again
4. Should NOT pick up echo or false triggers
5. Should wait appropriately before listening

## Configuration

You can adjust these values in `voice.py`:

```python
# Wait times
wait_after_tts()  # Adjusts based on time since TTS

# Energy threshold
recognizer.energy_threshold = 300  # Base threshold
recognizer.energy_threshold = max(400, original_threshold + 100)  # After TTS

# Ambient noise adjustment
recognizer.adjust_for_ambient_noise(source, duration=0.8)  # First pass
recognizer.adjust_for_ambient_noise(source, duration=0.5)  # Second pass
```

## Expected Behavior

✅ **Before Fix**: 
- Picks up TTS echo immediately after speaking
- False voice triggers
- Unstable listening

✅ **After Fix**:
- Waits appropriately after TTS
- Filters out echo effectively
- Stable, reliable voice recognition
- Smooth transitions between speaking and listening

## Notes

- The delays are optimized for typical TTS duration
- Energy threshold adjustment is automatic and temporary
- Microphone is reused for better performance
- All delays are non-blocking and don't affect responsiveness

