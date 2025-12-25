"""
Write Handler Module
Detects focused input fields and types content into them.
Supports both direct typing and LLM-generated content.
"""

import pyautogui
import time
import logging
from perception import perceive_screen
from ai_chat import ask_general

def find_focused_input_field() -> dict:
    """
    Find the currently focused input field on screen using vision.
    
    Returns:
        dict: {"x": int, "y": int, "type": str} or None if not found
    """
    try:
        perception = perceive_screen()
        
        # Check for focused element first
        focused = perception.get("focused_element")
        if focused and focused.get("type") in ["text_field", "input", "textarea"]:
            logging.info(f"[WRITE] Found focused element: {focused}")
            return {
                "x": focused.get("x"),
                "y": focused.get("y"),
                "type": focused.get("type", "text_field")
            }
        
        # Fallback: check text_fields and use the first one
        text_fields = perception.get("text_fields", [])
        if text_fields and len(text_fields) > 0:
            # Use the first text field (assuming it's the main one)
            field = text_fields[0]
            logging.info(f"[WRITE] Using first text field: {field}")
            return {
                "x": field.get("x"),
                "y": field.get("y"),
                "type": "text_field"
            }
        
        logging.warning("[WRITE] No input field found on screen")
        return None
        
    except Exception as e:
        logging.error(f"[WRITE ERROR] Failed to find input field: {e}")
        return None

def type_into_field(text: str, click_field: bool = True, field_pos: dict = None):
    """
    Type text into a field. If field_pos is provided, clicks there first.
    Otherwise tries to find focused field using vision.
    
    Args:
        text: Text to type
        click_field: Whether to click the field first (if field_pos provided)
        field_pos: Optional dict with {"x": int, "y": int}
    
    Returns:
        bool: True if successful
    """
    try:
        pyautogui.FAILSAFE = True
        
        # If field position provided and we should click it
        if field_pos and click_field:
            x, y = field_pos.get("x"), field_pos.get("y")
            if x and y:
                logging.info(f"[WRITE] Clicking field at ({x}, {y})")
                pyautogui.click(x, y)
                time.sleep(0.3)  # Wait for field to be focused
        
        # Select all first (to replace existing text if any)
        # This is optional - comment out if you want to append instead
        # pyautogui.hotkey("ctrl", "a")
        # time.sleep(0.1)
        
        # Type the text
        logging.info(f"[WRITE] Typing text: {text[:50]}...")
        pyautogui.write(text, interval=0.05)
        time.sleep(0.2)
        
        logging.info("[WRITE] Successfully typed text")
        return True
        
    except Exception as e:
        logging.error(f"[WRITE ERROR] Failed to type text: {e}")
        return False

def write_directly(command: str) -> bool:
    """
    Extract the text to write from command and type it directly.
    Example: "write hello world" -> types "hello world"
    
    Args:
        command: User command (e.g., "write hello world", "type this text")
    
    Returns:
        bool: True if successful
    """
    try:
        # Extract text after "write" or "type"
        text = command.lower()
        for prefix in ["write", "type", "enter"]:
            if text.startswith(prefix):
                # Get text after the prefix
                extracted = command[len(prefix):].strip()
                if extracted:
                    # Find input field and type
                    field_pos = find_focused_input_field()
                    return type_into_field(extracted, click_field=(field_pos is not None), field_pos=field_pos)
        
        logging.warning(f"[WRITE] Could not extract text from command: {command}")
        return False
        
    except Exception as e:
        logging.error(f"[WRITE ERROR] write_directly failed: {e}")
        return False

def write_with_llm(command: str) -> bool:
    """
    Use LLM to generate content based on request, then type it.
    Example: "write a poem" -> LLM generates poem -> types it
    
    Args:
        command: User command (e.g., "write a poem", "write a story")
    
    Returns:
        bool: True if successful
    """
    try:
        # Determine if this is a content generation request
        generation_keywords = ["poem", "story", "essay", "letter", "email", "article", "code", "script"]
        is_generation = any(keyword in command.lower() for keyword in generation_keywords)
        
        if not is_generation:
            # Not a generation request, use direct write
            return write_directly(command)
        
        # Generate content using LLM
        logging.info(f"[WRITE] Generating content for: {command}")
        
        # Enhanced prompt for content generation
        generation_prompt = f"""Generate the requested content. Be creative and detailed.
        
User request: {command}

Generate ONLY the content itself. No explanations, no meta-commentary, just the content.
If it's a poem, make it well-structured with verses.
If it's a story, make it engaging and complete.
Keep it concise but complete."""
        
        generated_content = ask_general(generation_prompt)
        
        if not generated_content or not generated_content.strip():
            logging.error("[WRITE] LLM generated empty content")
            return False
        
        logging.info(f"[WRITE] Generated content: {len(generated_content)} characters")
        
        # Find input field and type generated content
        field_pos = find_focused_input_field()
        return type_into_field(generated_content, click_field=(field_pos is not None), field_pos=field_pos)
        
    except Exception as e:
        logging.error(f"[WRITE ERROR] write_with_llm failed: {e}")
        return False

def extract_file_path_from_command(command: str) -> tuple:
    """
    Extract file path from command like "write X in file.txt in folder".
    
    Patterns:
    - "write X in file.txt"
    - "write X in file.txt in folder"
    - "write X to file.txt"
    - "write X to file.txt in folder"
    
    Returns:
        tuple: (content_request, file_path) or (None, None) if no file path found
    """
    import re
    import os
    
    command_lower = command.lower()
    
    # Patterns to match file paths
    # Look for "in/to <filename>" or "in/to <filename> in <folder>"
    patterns = [
        r'in\s+([^\s]+\.(txt|md|py|js|html|css|json|xml|csv|log))\s+in\s+([^\s]+)',  # "in file.txt in folder"
        r'to\s+([^\s]+\.(txt|md|py|js|html|css|json|xml|csv|log))\s+in\s+([^\s]+)',  # "to file.txt in folder"
        r'in\s+([^\s]+\.(txt|md|py|js|html|css|json|xml|csv|log))',  # "in file.txt"
        r'to\s+([^\s]+\.(txt|md|py|js|html|css|json|xml|csv|log))',  # "to file.txt"
    ]
    
    file_path = None
    folder = None
    filename = None
    
    for pattern in patterns:
        match = re.search(pattern, command_lower)
        if match:
            if len(match.groups()) == 3:  # "in file.txt in folder"
                filename = match.group(1)
                folder = match.group(3)
            else:  # "in file.txt" or "to file.txt"
                filename = match.group(1)
            break
    
    if filename:
        # Construct full path
        if folder:
            # Path with folder: "folder/filename.txt"
            file_path = os.path.join(folder, filename)
        else:
            # Just filename: "filename.txt"
            file_path = filename
        
        # Extract content request (everything before "in/to file.txt")
        # Remove "write" prefix and file path part
        content_request = command
        for prefix in ["in", "to"]:
            # Find where "in/to filename" starts
            pattern = rf'{prefix}\s+{re.escape(filename)}'
            match = re.search(pattern, content_request, re.IGNORECASE)
            if match:
                content_request = content_request[:match.start()].strip()
                # Remove "write" prefix if present
                if content_request.lower().startswith("write"):
                    content_request = content_request[5:].strip()
                break
        
        logging.info(f"[WRITE] Extracted file path: {file_path}, content request: {content_request}")
        return (content_request, file_path)
    
    return (None, None)

def smart_write(command: str) -> dict:
    """
    Intelligently determine whether to write directly or generate content with LLM.
    
    DIFFERENCE:
    - "type X" = Direct typing (types exactly what user says, NO LLM)
    - "write X" = ALWAYS uses LLM first, then types the LLM response (for ANY content)
    
    Args:
        command: User command
    
    Returns:
        dict: {
            "success": bool,
            "method": str,  # "direct" or "generated"
            "message": str
        }
    """
    try:
        import os
        from file_ops import write_file
        
        command_lower = command.lower().strip()
        
        # Check if command contains a file path FIRST
        content_request, file_path = extract_file_path_from_command(command)
        
        # If file path detected, write to file instead of input field
        if file_path:
            logging.info(f"[WRITE] File path detected: {file_path}, writing to file instead of input field")
            
            # If command starts with "type", extract text directly
            if command_lower.startswith("type"):
                text_to_write = command[len("type"):].strip()
                # Remove file path part
                for prefix in ["in", "to"]:
                    if f"{prefix} {file_path.split('/')[-1]}" in text_to_write.lower():
                        text_to_write = text_to_write[:text_to_write.lower().find(f"{prefix} {file_path.split('/')[-1]}")].strip()
                        break
                
                if not text_to_write:
                    return {
                        "success": False,
                        "method": "file",
                        "message": "No text provided to write to file"
                    }
                
                # Write directly to file
                try:
                    write_file(file_path, text_to_write)
                    return {
                        "success": True,
                        "method": "file",
                        "message": f"Wrote to {file_path}"
                    }
                except Exception as e:
                    logging.error(f"[WRITE] Failed to write to file: {e}")
                    return {
                        "success": False,
                        "method": "file",
                        "message": f"Failed to write to {file_path}: {str(e)}"
                    }
            
            # If command starts with "write", use LLM to generate content
            if command_lower.startswith("write"):
                # Use content_request if extracted, otherwise use full command
                write_request = content_request if content_request else command[len("write"):].strip()
                
                if not write_request:
                    return {
                        "success": False,
                        "method": "file",
                        "message": "No request provided after 'write'"
                    }
                
                # Determine content type for better generation
                content_type = "content"
                if "poem" in command_lower:
                    content_type = "poem"
                elif "quote" in command_lower or "quotes" in command_lower:
                    content_type = "quote"
                elif "story" in command_lower:
                    content_type = "story"
                elif "essay" in command_lower:
                    content_type = "essay"
                
                # Generate content with specific instructions based on type
                if content_type == "quote":
                    generation_prompt = f"""The user wants to write a quote. Request: {write_request}

Generate ONLY the quote itself. No explanations, no meta-commentary, no introduction text like "Here is a quote:" or "Here's a quote:", just the quote text directly.
Make it inspirational, meaningful, and well-written (50-200 words)."""
                elif content_type == "poem":
                    generation_prompt = f"""The user wants to write a poem. Request: {write_request}

Generate ONLY the poem itself. No explanations, no meta-commentary, no introduction text like "Here is a poem:", just the poem text directly.
Make it well-structured with verses/paragraphs, creative, and meaningful (100-300 words)."""
                else:
                    # For general "write" requests
                    generation_prompt = f"""The user wants to write: {write_request}

Generate appropriate content based on what they want to write. If they said "write hello", generate a greeting or message. If they said "write about X", write about that topic.
Generate ONLY the content itself. No explanations, no meta-commentary, no introduction text. Just the content to write.
Keep it concise and appropriate (50-200 words for simple requests, 100-300 words for complex topics)."""
                
                generated_content = ask_general(generation_prompt)
                
                if not generated_content or not generated_content.strip():
                    return {
                        "success": False,
                        "method": "file",
                        "message": "Failed to generate content"
                    }
                
                # Write generated content to file
                try:
                    write_file(file_path, generated_content.strip())
                    return {
                        "success": True,
                        "method": "file",
                        "message": f"Generated and wrote {len(generated_content)} characters to {file_path}"
                    }
                except Exception as e:
                    logging.error(f"[WRITE] Failed to write to file: {e}")
                    return {
                        "success": False,
                        "method": "file",
                        "message": f"Failed to write to {file_path}: {str(e)}"
                    }
        
        # No file path detected - write to input field as before
        # If command starts with "type", ALWAYS do direct typing (no LLM generation)
        if command_lower.startswith("type"):
            logging.info(f"[WRITE] Detected 'type' command - direct typing only: {command}")
            text_to_write = command[len("type"):].strip()
            if not text_to_write:
                return {
                    "success": False,
                    "method": "direct",
                    "message": "No text provided after 'type'"
                }
            
            # Type directly into focused field
            field_pos = find_focused_input_field()
            success = type_into_field(
                text_to_write,
                click_field=(field_pos is not None),
                field_pos=field_pos
            )
            
            if not success and field_pos is None:
                logging.info("[WRITE] Vision detection failed, attempting to type into focused field")
                success = type_into_field(text_to_write, click_field=False, field_pos=None)
            
            return {
                "success": success,
                "method": "direct",
                "message": f"Typed: {text_to_write[:50]}..." if success else "Failed to type text"
            }
        
        # If command starts with "write", ALWAYS use LLM (never direct typing)
        if command_lower.startswith("write"):
            logging.info(f"[WRITE] Detected 'write' command - using LLM: {command}")
            
            # Extract the request after "write"
            write_request = command[len("write"):].strip()
            if not write_request:
                return {
                    "success": False,
                    "method": "generated",
                    "message": "No request provided after 'write'"
                }
            
            # Determine content type for better generation
            content_type = "content"
            if "poem" in command_lower:
                content_type = "poem"
            elif "quote" in command_lower or "quotes" in command_lower:
                content_type = "quote"
            elif "story" in command_lower:
                content_type = "story"
            elif "essay" in command_lower:
                content_type = "essay"
            
            # Generate content with specific instructions based on type
            if content_type == "quote":
                generation_prompt = f"""The user wants to write a quote. Request: {command}

Generate ONLY the quote itself. No explanations, no meta-commentary, no introduction text like "Here is a quote:" or "Here's a quote:", just the quote text directly.
Make it inspirational, meaningful, and well-written (50-200 words)."""
            elif content_type == "poem":
                generation_prompt = f"""The user wants to write a poem. Request: {command}

Generate ONLY the poem itself. No explanations, no meta-commentary, no introduction text like "Here is a poem:", just the poem text directly.
Make it well-structured with verses/paragraphs, creative, and meaningful (100-300 words)."""
            else:
                # For general "write" requests (e.g., "write hello", "write about dogs")
                generation_prompt = f"""The user wants to write: {write_request}

Generate appropriate content based on what they want to write. If they said "write hello", generate a greeting or message. If they said "write about X", write about that topic.
Generate ONLY the content itself. No explanations, no meta-commentary, no introduction text. Just the content to write.
Keep it concise and appropriate (50-200 words for simple requests, 100-300 words for complex topics)."""
            
            generated_content = ask_general(generation_prompt)
            
            if not generated_content or not generated_content.strip():
                return {
                    "success": False,
                    "method": "generated",
                    "message": "Failed to generate content"
                }
            
            # Type the generated content
            field_pos = find_focused_input_field()
            success = type_into_field(
                generated_content.strip(),
                click_field=(field_pos is not None),
                field_pos=field_pos
            )
            
            # If vision-based detection failed, try typing into currently focused field
            if not success and field_pos is None:
                logging.info("[WRITE] Vision detection failed, attempting to type into focused field")
                success = type_into_field(generated_content.strip(), click_field=False, field_pos=None)
            
            return {
                "success": success,
                "method": "generated",
                "message": f"Generated and typed {len(generated_content)} characters" if success else "Failed to type generated content"
            }
        else:
            # Handle "enter" or other prefixes as direct typing (fallback)
            logging.info(f"[WRITE] Detected other write command (direct typing): {command}")
            
            # Extract text after enter/other prefixes
            text_to_write = None
            for prefix in ["enter"]:
                if command_lower.startswith(prefix):
                    extracted = command[len(prefix):].strip()
                    if extracted:
                        text_to_write = extracted
                        break
            
            if not text_to_write:
                # If no prefix matched, use the whole command as text (fallback)
                text_to_write = command.strip()
            
            # Type directly into focused field
            field_pos = find_focused_input_field()
            success = type_into_field(
                text_to_write,
                click_field=(field_pos is not None),
                field_pos=field_pos
            )
            
            # If vision-based detection failed, try typing into currently focused field
            if not success and field_pos is None:
                logging.info("[WRITE] Vision detection failed, attempting to type into focused field")
                success = type_into_field(text_to_write, click_field=False, field_pos=None)
            
            return {
                "success": success,
                "method": "direct",
                "message": f"Typed text: {text_to_write[:50]}..." if success else "Failed to type text"
            }
            
    except Exception as e:
        logging.error(f"[WRITE ERROR] smart_write failed: {e}")
        import traceback
        logging.error(traceback.format_exc())
        return {
            "success": False,
            "method": "error",
            "message": f"Error: {str(e)}"
        }

