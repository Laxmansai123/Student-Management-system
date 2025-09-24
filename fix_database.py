#!/usr/bin/env python
"""
Database fix script to add time fields to leave tables
Run this script to manually add the missing columns
"""

import os
import django
import sys

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_management_system.settings')
django.setup()

from django.db import connection

def add_time_columns():
    """Add time columns to leave tables"""
    cursor = connection.cursor()
    
    try:
        # Add columns to student leave table
        print("Adding time columns to student leave table...")
        cursor.execute("""
            ALTER TABLE student_management_app_leavereportstudent 
            ADD COLUMN leave_start_time TIME NULL,
            ADD COLUMN leave_end_time TIME NULL
        """)
        print("✅ Student leave table updated successfully")
        
        # Add columns to staff leave table  
        print("Adding date and time columns to staff leave table...")
        cursor.execute("""
            ALTER TABLE student_management_app_leavereportstaff 
            ADD COLUMN leave_start_date DATE NULL,
            ADD COLUMN leave_end_date DATE NULL,
            ADD COLUMN leave_start_time TIME NULL,
            ADD COLUMN leave_end_time TIME NULL
        """)
        print("✅ Staff leave table updated successfully")
        
        print("\n🎉 Database update completed successfully!")
        print("You can now use the leave application with time selection.")
        
    except Exception as e:
        if "Duplicate column name" in str(e):
            print("⚠️  Columns already exist. Database is up to date.")
        else:
            print(f"❌ Error updating database: {e}")
            print("\nTrying alternative approach...")
            
            # Check if columns exist
            cursor.execute("DESCRIBE student_management_app_leavereportstudent")
            student_columns = [row[0] for row in cursor.fetchall()]
            
            if 'leave_start_time' not in student_columns:
                cursor.execute("ALTER TABLE student_management_app_leavereportstudent ADD COLUMN leave_start_time TIME NULL")
                print("✅ Added leave_start_time to student table")
                
            if 'leave_end_time' not in student_columns:
                cursor.execute("ALTER TABLE student_management_app_leavereportstudent ADD COLUMN leave_end_time TIME NULL")
                print("✅ Added leave_end_time to student table")
            
            cursor.execute("DESCRIBE student_management_app_leavereportstaff")
            staff_columns = [row[0] for row in cursor.fetchall()]
            
            if 'leave_start_date' not in staff_columns:
                cursor.execute("ALTER TABLE student_management_app_leavereportstaff ADD COLUMN leave_start_date DATE NULL")
                print("✅ Added leave_start_date to staff table")
                
            if 'leave_end_date' not in staff_columns:
                cursor.execute("ALTER TABLE student_management_app_leavereportstaff ADD COLUMN leave_end_date DATE NULL")
                print("✅ Added leave_end_date to staff table")
                
            if 'leave_start_time' not in staff_columns:
                cursor.execute("ALTER TABLE student_management_app_leavereportstaff ADD COLUMN leave_start_time TIME NULL")
                print("✅ Added leave_start_time to staff table")
                
            if 'leave_end_time' not in staff_columns:
                cursor.execute("ALTER TABLE student_management_app_leavereportstaff ADD COLUMN leave_end_time TIME NULL")
                print("✅ Added leave_end_time to staff table")
    
    finally:
        cursor.close()

if __name__ == "__main__":
    add_time_columns()
