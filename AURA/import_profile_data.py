"""
Script to import user profile data safely (excluding blocked/sensitive fields).

Usage:
    python import_profile_data.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from form_intelligence.profile_store import get_profile_store
import json

# User's profile data (safe fields only - sensitive data excluded)
PROFILE_DATA = {
    # Personal info
    "first_name": "Lokesh",
    "middle_name": "Kumar",
    "last_name": "Guntreddi",
    "full_name": "Lokesh Kumar Guntreddi",
    "gender": "Male",
    "date_of_birth": "2004-08-14",
    "age": "21",
    "nationality": "Indian",
    "marital_status": "Single",
    "blood_group": "O+",
    
    # Contact info
    "email": "lokesh.kumar.g@example.com",
    "alternate_email": "lokesh.alt@example.com",
    "phone": "+91-9876543210",
    "phone_primary": "+91-9876543210",
    "phone_secondary": "+91-9123456789",
    "whatsapp_number": "+91-9876543210",
    "mobile": "+91-9876543210",
    
    # Current Address
    "address": "12-3-45/A, MG Road, Near Metro Station, Ameerpet, Hyderabad, Telangana 500016, India",
    "current_address": "12-3-45/A, MG Road, Near Metro Station, Ameerpet, Hyderabad, Telangana 500016, India",
    "house_no": "12-3-45/A",
    "street": "MG Road",
    "landmark": "Near Metro Station",
    "area": "Ameerpet",
    "city": "Hyderabad",
    "district": "Hyderabad",
    "state": "Telangana",
    "postal_code": "500016",
    "zip": "500016",
    "country": "India",
    
    # Permanent Address
    "permanent_address": "8-112, Main Road, Government School, Chintalapudi, Darsi, Prakasam, Andhra Pradesh 523247, India",
    "permanent_city": "Prakasam",
    "permanent_state": "Andhra Pradesh",
    "permanent_zip": "523247",
    "permanent_country": "India",
    
    # Education
    "college": "XYZ Institute of Technology",
    "college_name": "XYZ Institute of Technology",
    "university": "Jawaharlal Nehru Technological University",
    "highest_qualification": "B.Tech",
    "degree": "B.Tech",
    "branch": "Computer Science and Engineering",
    "cgpa": "8.4",
    "year_of_graduation": "2027",
    
    # Employment
    "employment_status": "Student",
    "job_title": "Student",
    "company": "",
    "experience_years": "1",
    
    # Online Profiles
    "github_url": "https://github.com/lokesh-example",
    "linkedin_url": "https://linkedin.com/in/lokesh-example",
    "portfolio_url": "https://lokesh.dev",
    "website": "https://lokesh.dev",
    "twitter_url": "https://twitter.com/lokesh_example",
    
    # Preferences
    "language_preference": "English, Telugu",
    "timezone": "Asia/Kolkata",
    "username": "lokesh_g",
}

def import_profile():
    """Import profile data safely (excluding blocked fields)"""
    profile = get_profile_store()
    
    print("\n=== Importing Profile Data ===")
    print("Storing safe fields only (sensitive data excluded for security)...\n")
    
    stored_count = 0
    skipped_count = 0
    
    for field_key, field_value in PROFILE_DATA.items():
        # Skip empty values
        if not field_value or (isinstance(field_value, str) and not field_value.strip()):
            continue
            
        # Convert to string if needed
        value_str = str(field_value) if not isinstance(field_value, str) else field_value
        
        # Store the field
        success = profile.set(field_key, value_str)
        if success:
            print(f"  [OK] Stored: {field_key}")
            stored_count += 1
        else:
            print(f"  [SKIP] Skipped: {field_key} (blocked or invalid)")
            skipped_count += 1
    
    print(f"\n=== Import Complete ===")
    print(f"  [OK] Stored: {stored_count} fields")
    print(f"  [SKIP] Skipped: {skipped_count} fields")
    print(f"\nProfile file location: {profile.profile_path}")
    print("\nNote: Sensitive fields (Aadhaar, PAN, passwords, etc.) were NOT stored for security.")
    print("      These should never be stored in the profile system.\n")

if __name__ == "__main__":
    import_profile()

