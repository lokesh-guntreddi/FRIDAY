"""
Simple script to store user profile data for form filling.

Usage:
    python store_profile.py
    
Or use voice commands:
    "Friday store my email as user@example.com"
    "Friday store my name as John Doe"
    "Friday store my phone as 1234567890"
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from form_intelligence.profile_store import get_profile_store
import json

def print_profile_fields():
    """Print current profile fields"""
    profile = get_profile_store()
    fields = profile.list_fields()
    
    if fields:
        print("\n=== Current Profile Data ===")
        for key, value in fields.items():
            print(f"  {key}: {value}")
    else:
        print("\n=== No profile data stored yet ===")

def store_field_interactive():
    """Interactive mode to store profile fields"""
    profile = get_profile_store()
    
    print("\n=== FRIDAY Profile Data Storage ===")
    print("Store your information for automatic form filling.")
    print("Type 'done' when finished.\n")
    
    # Common fields to ask for
    common_fields = {
        "name": "Full Name",
        "email": "Email Address",
        "phone": "Phone Number",
        "address": "Address",
        "city": "City",
        "state": "State",
        "zip": "ZIP/Postal Code",
        "country": "Country",
        "company": "Company/Organization",
        "college": "College/University",
        "linkedin_url": "LinkedIn Profile URL",
        "github_url": "GitHub Profile URL",
    }
    
    # Ask for each field
    for field_key, field_label in common_fields.items():
        current_value = profile.get(field_key)
        if current_value:
            response = input(f"{field_label} (current: {current_value}) [Enter to keep, or type new value]: ").strip()
            if response:
                profile.set(field_key, response)
                print(f"  ✓ Stored {field_label}")
        else:
            response = input(f"{field_label}: ").strip()
            if response.lower() == 'done':
                break
            if response:
                profile.set(field_key, response)
                print(f"  ✓ Stored {field_label}")
    
    # Allow custom fields
    print("\nYou can add more fields now (or press Enter to finish):")
    while True:
        field_name = input("Field name (or Enter to finish): ").strip()
        if not field_name:
            break
        field_value = input(f"{field_name} value: ").strip()
        if field_value:
            profile.set(field_name, field_value)
            print(f"  ✓ Stored {field_name}")
    
    print("\n=== Profile saved! ===")
    print_profile_fields()
    print(f"\nProfile file location: {profile.profile_path}")

def store_field(field_key: str, value: str):
    """Store a single field"""
    profile = get_profile_store()
    success = profile.set(field_key, value)
    if success:
        print(f"✓ Stored {field_key}")
        return True
    else:
        print(f"✗ Failed to store {field_key} (may be blocked field)")
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Command line mode: python store_profile.py email user@example.com
        if len(sys.argv) >= 3:
            field_key = sys.argv[1]
            value = " ".join(sys.argv[2:])
            store_field(field_key, value)
        else:
            print("Usage: python store_profile.py <field_key> <value>")
            print("Example: python store_profile.py email user@example.com")
    else:
        # Interactive mode
        print_profile_fields()
        store_field_interactive()

