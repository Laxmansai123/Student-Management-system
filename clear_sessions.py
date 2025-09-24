import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_management_system.settings')
django.setup()

from django.contrib.sessions.models import Session

def clear_all_sessions():
    """Delete all session data to fix 'Incorrect padding' errors caused by corrupted sessions."""
    count = Session.objects.all().count()
    Session.objects.all().delete()
    print(f"Cleared {count} session records from the database.")
    
if __name__ == "__main__":
    clear_all_sessions()
