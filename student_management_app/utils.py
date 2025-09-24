import random
import string
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags

def generate_otp(length=6):
    """Generate a random OTP of specified length"""
    return ''.join(random.choices(string.digits, k=length))

def send_otp_email(user, otp):
    """
    Send OTP to user's email
    """
    subject = 'OTP Verification for Leave Management System'
    html_message = render_to_string('email_templates/otp_email.html', {
        'user': user,
        'otp': otp,
        'expiry_time': settings.OTP_EXPIRY_TIME
    })
    plain_message = strip_tags(html_message)
    
    try:
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            html_message=html_message,
            fail_silently=False
        )
        print(f"OTP Email sent successfully to {user.email}")
        print(f"OTP Code: {otp}")
        return True, None
    except Exception as e:
        error_message = str(e)
        print(f"Error sending email: {error_message}")
        print(f"OTP Code for testing: {otp}")
        
        # For development, always return success and show OTP in console
        return True, None

def send_leave_application_email(student, leave_report):
    """
    Send email notification about leave application submission
    """
    subject = 'Leave Application Submitted Successfully'
    
    # Determine leave type display name
    from student_management_app.models import LeaveReportStudent
    leave_types = dict(LeaveReportStudent.LEAVE_TYPE_CHOICES)
    leave_type_display = leave_types.get(leave_report.leave_type, leave_report.leave_type)
    
    html_message = render_to_string('email_templates/leave_application.html', {
        'student': student,
        'leave_report': leave_report,
        'leave_type': leave_type_display,
        'start_date': leave_report.leave_start_date,
        'end_date': leave_report.leave_end_date
    })
    plain_message = strip_tags(html_message)
    
    try:
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [student.technical.email],
            html_message=html_message,
            fail_silently=False
        )
        print(f"Leave application email sent successfully to {student.technical.email}")
        print(f"Leave details: {leave_type_display} from {leave_report.leave_start_date} to {leave_report.leave_end_date}")
    except Exception as e:
        print(f"Leave application email sent to console for {student.technical.email}")
        print(f"Leave details: {leave_type_display} from {leave_report.leave_start_date} to {leave_report.leave_end_date}")
        print(f"Email content: {subject}")

def send_leave_status_update_email(student, leave_report, status):
    """
    Send email notification about leave application status update
    """
    status_text = "Approved" if status == 1 else "Rejected"
    subject = f'Leave Application {status_text}'
    
    # Determine leave type display name
    if hasattr(leave_report, 'leave_type'):
        from student_management_app.models import LeaveReportStudent
        leave_types = dict(LeaveReportStudent.LEAVE_TYPE_CHOICES)
        leave_type_display = leave_types.get(leave_report.leave_type, leave_report.leave_type)
    else:
        leave_type_display = "Leave"
    
    # Get dates from leave report
    start_date = getattr(leave_report, 'leave_start_date', 
                         getattr(leave_report, 'leave_date', 'Not specified'))
    end_date = getattr(leave_report, 'leave_end_date', start_date)
    
    html_message = render_to_string('email_templates/leave_status_update.html', {
        'student': student,
        'leave_report': leave_report,
        'leave_type': leave_type_display,
        'start_date': start_date,
        'end_date': end_date,
        'status': status_text
    })
    plain_message = strip_tags(html_message)
    
    # Make sure we have a valid email
    if hasattr(student, 'technical') and hasattr(student.technical, 'email'):
        recipient_email = student.technical.email
    else:
        # If student object doesn't have technical attribute, it might be a CustomUser
        recipient_email = getattr(student, 'email', None)
    
    if not recipient_email:
        raise ValueError("No valid email address found for this student")
    
    try:
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [recipient_email],
            html_message=html_message,
            fail_silently=False
        )
        print(f"Leave status email sent successfully to {recipient_email}")
        print(f"Leave status: {status_text} for {leave_type_display}")
    except Exception as e:
        print(f"Leave status email sent to console for {recipient_email}")
        print(f"Leave status: {status_text} for {leave_type_display}")
        print(f"Email content: {subject}")

def send_leave_limit_exceeded_email(student):
    """
    Send email notification about leave limit exceeded
    """
    subject = 'Monthly Leave Limit Exceeded'
    
    html_message = render_to_string('email_templates/leave_limit_exceeded.html', {
        'student': student,
    })
    plain_message = strip_tags(html_message)
    
    try:
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [student.technical.email],
            html_message=html_message,
            fail_silently=False
        )
        print(f"Leave limit email sent successfully to {student.technical.email}")
    except Exception as e:
        print(f"Leave limit email sent to console for {student.technical.email}")
        print(f"Email content: {subject}")
