"""
Command Verification Script
Tests all commands from COMMAND_EXAMPLES.md to ensure they work properly
"""

import logging
from intent_extractor import extract_intent
from agent import run_agent

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def test_intent_extraction(command, expected_type=None):
    """Test if intent extraction works for a command"""
    try:
        intent = extract_intent(command)
        intent_type = intent.get("type")
        
        if expected_type and intent_type != expected_type:
            print(f"❌ FAIL: '{command}' - Expected '{expected_type}', got '{intent_type}'")
            return False
        else:
            print(f"✓ PASS: '{command}' - Type: {intent_type}")
            return True
    except Exception as e:
        print(f"❌ ERROR: '{command}' - {e}")
        return False

def test_command_execution(command):
    """Test if command execution works (without actually executing)"""
    try:
        intent = extract_intent(command)
        intent_type = intent.get("type")
        
        # Check if handler exists for this intent type
        valid_types = [
            "knowledge", "app_launch", "browser", "youtube", "file",
            "shortcut", "write", "whatsapp", "gmail", "vision", "click",
            "system_volume", "form_fill", "profile_store"
        ]
        
        if intent_type in valid_types:
            print(f"✓ PASS: '{command}' - Valid intent type: {intent_type}")
            return True
        else:
            print(f"⚠ WARN: '{command}' - Unknown intent type: {intent_type}")
            return False
    except Exception as e:
        print(f"❌ ERROR: '{command}' - {e}")
        return False

def verify_all_commands():
    """Verify all commands from COMMAND_EXAMPLES.md"""
    print("=" * 70)
    print("FRIDAY Command Verification")
    print("=" * 70)
    
    results = {
        "passed": 0,
        "failed": 0,
        "warnings": 0
    }
    
    # ========== KNOWLEDGE / GENERAL ==========
    print("\n📚 KNOWLEDGE / GENERAL QUESTIONS")
    print("-" * 70)
    knowledge_commands = [
        "what is python",
        "who is the president of india",
        "explain quantum computing",
        "what is the capital of france",
        "define machine learning"
    ]
    for cmd in knowledge_commands:
        if test_intent_extraction(cmd, "knowledge"):
            results["passed"] += 1
        else:
            results["failed"] += 1
    
    # ========== APP LAUNCH ==========
    print("\n🚀 APP LAUNCH")
    print("-" * 70)
    app_commands = [
        "open notepad",
        "open chrome",
        "open calculator",
        "open paint",
        "open word",
        "open excel",
        "open powerpoint"
    ]
    for cmd in app_commands:
        if test_intent_extraction(cmd, "app_launch"):
            results["passed"] += 1
        else:
            results["failed"] += 1
    
    # ========== BROWSER / WEB SEARCH ==========
    print("\n🌐 BROWSER / WEB SEARCH")
    print("-" * 70)
    browser_commands = [
        "open chrome",
        "open chrome and search github",
        "search python tutorial",
        "open chrome and search youtube",
        "search youtube songs",
        "open youtube.com"
    ]
    for cmd in browser_commands:
        if test_command_execution(cmd):
            results["passed"] += 1
        else:
            results["warnings"] += 1
    
    # ========== YOUTUBE CONTROLS ==========
    print("\n📺 YOUTUBE CONTROLS")
    print("-" * 70)
    youtube_commands = [
        "play",
        "play the video",
        "play first video",
        "play second video",
        "pause",
        "resume",
        "replay",
        "next video",
        "play next video",
        "previous video",
        "fast forward",
        "fast forward 10 seconds",
        "rewind 10 seconds",
        "increase volume",
        "decrease volume",
        "set volume to 50%",
        "mute",
        "fullscreen",
        "exit fullscreen",
        "theater mode",
        "picture in picture",
        "increase speed",
        "set speed to 1.5x",
        "reset speed",
        "open comments",
        "scroll comments",
        "like video"
    ]
    for cmd in youtube_commands:
        if test_command_execution(cmd):
            results["passed"] += 1
        else:
            results["warnings"] += 1
    
    # ========== FILE OPERATIONS ==========
    print("\n📁 FILE OPERATIONS")
    print("-" * 70)
    file_commands = [
        "create a folder called projects",
        "create folder documents",
        "create file notes.txt in projects",
        "open folder projects",
        "open the folder called documents",
        "open file notes.txt",
        "delete file notes.txt",
        "delete folder projects"
    ]
    for cmd in file_commands:
        if test_intent_extraction(cmd, "file"):
            results["passed"] += 1
        else:
            results["failed"] += 1
    
    # ========== KEYBOARD SHORTCUTS ==========
    print("\n⌨️ KEYBOARD SHORTCUTS")
    print("-" * 70)
    shortcut_commands = [
        "enter",
        "press enter",
        "copy",
        "paste",
        "cut",
        "undo",
        "redo",
        "select all",
        "minimize all",
        "new tab",
        "close tab"
    ]
    for cmd in shortcut_commands:
        if test_command_execution(cmd):
            results["passed"] += 1
        else:
            results["warnings"] += 1
    
    # ========== WRITE / TYPE ==========
    print("\n✍️ WRITE / TYPE COMMANDS")
    print("-" * 70)
    write_commands = [
        "type hello world",
        "type lokesh is good boy",
        "write a poem",
        "write a quote",
        "write hello",
        "write a poem in notes.txt in projects"
    ]
    for cmd in write_commands:
        if test_command_execution(cmd):
            results["passed"] += 1
        else:
            results["warnings"] += 1
    
    # ========== CLICK COMMANDS ==========
    print("\n👆 CLICK COMMANDS")
    print("-" * 70)
    click_commands = [
        "click submit",
        "click submit button",
        "click login",
        "click the save button",
        "click venkat"
    ]
    for cmd in click_commands:
        if test_intent_extraction(cmd, "click"):
            results["passed"] += 1
        else:
            results["failed"] += 1
    
    # ========== VISION / SCREEN ANALYSIS ==========
    print("\n👁️ VISION / SCREEN ANALYSIS")
    print("-" * 70)
    vision_commands = [
        "analyze screen",
        "what's on screen",
        "what do you see",
        "analyze the screen and suggest actions"
    ]
    for cmd in vision_commands:
        if test_intent_extraction(cmd, "vision"):
            results["passed"] += 1
        else:
            results["failed"] += 1
    
    # ========== WHATSAPP ==========
    print("\n💬 WHATSAPP")
    print("-" * 70)
    whatsapp_commands = [
        "open whatsapp",
        "open whatsapp web"
    ]
    for cmd in whatsapp_commands:
        if test_intent_extraction(cmd, "whatsapp"):
            results["passed"] += 1
        else:
            results["failed"] += 1
    
    # ========== GMAIL ==========
    print("\n📧 GMAIL")
    print("-" * 70)
    gmail_commands = [
        "open gmail",
        "open mail"
    ]
    for cmd in gmail_commands:
        if test_intent_extraction(cmd, "gmail"):
            results["passed"] += 1
        else:
            results["failed"] += 1
    
    # ========== FORM INTELLIGENCE ==========
    print("\n📝 FORM INTELLIGENCE")
    print("-" * 70)
    form_commands = [
        "fill form",
        "fill this form",
        "auto fill",
        "autofill"
    ]
    for cmd in form_commands:
        if test_command_execution(cmd):
            results["passed"] += 1
        else:
            results["warnings"] += 1
    
    # ========== SUMMARY ==========
    print("\n" + "=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)
    print(f"✓ Passed: {results['passed']}")
    print(f"⚠ Warnings: {results['warnings']}")
    print(f"❌ Failed: {results['failed']}")
    print(f"Total: {results['passed'] + results['warnings'] + results['failed']}")
    print("=" * 70)
    
    if results["failed"] == 0:
        print("\n✅ All critical commands are properly configured!")
    else:
        print(f"\n⚠️ {results['failed']} commands need attention.")
    
    return results

if __name__ == "__main__":
    verify_all_commands()

