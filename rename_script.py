#!/usr/bin/env python
"""
Bulk rename script to change "admin" to "technical" and "staff" to "advisor" 
throughout the Django project templates and files.
"""

import os
import re

def rename_in_file(file_path):
    """Replace terms in a single file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Replace "Staff" with "Advisor" (case sensitive)
        content = content.replace('Staff', 'Advisor')
        content = content.replace('staff', 'advisor')
        
        # Replace "Admin" with "Technical" (case sensitive) 
        content = content.replace('Admin', 'Technical')
        content = content.replace('admin', 'technical')
        
        # Special cases for specific contexts
        content = content.replace('Advisor Dashboard', 'Advisor Dashboard')
        content = content.replace('Technical Dashboard', 'Technical Dashboard')
        content = content.replace('Manage Advisors', 'Manage Advisors')
        content = content.replace('Add Advisor', 'Add Advisor')
        content = content.replace('Edit Advisor', 'Edit Advisor')
        content = content.replace('Advisor Home', 'Advisor Home')
        content = content.replace('Advisor Feedback', 'Advisor Feedback')
        
        # Write back if changed
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Updated: {file_path}")
            return True
        return False
        
    except Exception as e:
        print(f"❌ Error processing {file_path}: {e}")
        return False

def process_directory(directory):
    """Process all HTML and Python files in directory"""
    updated_files = []
    
    for root, dirs, files in os.walk(directory):
        # Skip virtual environment and migrations
        if 'venv' in root or '__pycache__' in root or 'migrations' in root:
            continue
            
        for file in files:
            if file.endswith(('.html', '.py')):
                file_path = os.path.join(root, file)
                if rename_in_file(file_path):
                    updated_files.append(file_path)
    
    return updated_files

if __name__ == "__main__":
    project_dir = "student_management_app"
    
    print("🔄 Starting bulk rename process...")
    print("📝 Changing 'admin' → 'technical' and 'staff' → 'advisor'")
    print()
    
    updated_files = process_directory(project_dir)
    
    print()
    print(f"🎉 Completed! Updated {len(updated_files)} files:")
    for file_path in updated_files:
        print(f"   - {file_path}")
    
    print()
    print("✅ All terminology has been updated throughout the project!")
