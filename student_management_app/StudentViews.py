from django.shortcuts import render, redirect
from django.http import HttpResponse, HttpResponseRedirect
from django.contrib import messages
from django.core.files.storage import FileSystemStorage #To upload Profile Picture
from django.urls import reverse
import datetime # To Parse input DateTime into Python Date Time Object
import calendar
from django.db.models import Q
import json
import datetime
import calendar
from django.shortcuts import render, redirect
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.contrib import messages
from django.core.files.storage import FileSystemStorage
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

from student_management_app.models import CustomUser, Advisors, Courses, Subjects, Students, Attendance, AttendanceReport, LeaveReportStudent, FeedBackStudent, StudentResult, Holiday
from student_management_app.utils import send_leave_application_email, send_leave_limit_exceeded_email


def student_home(request):
    try:
        student_obj = Students.objects.get(technical=request.user.id)
        student_course = student_obj.course_id
        
        # Initialize variables with default values
        total_attendance = 0
        attendance_present = 0
        attendance_absent = 0
        total_subjects = 0
        subject_name = []
        data_present = []
        data_absent = []
        
        # Get attendance stats
        total_attendance = AttendanceReport.objects.filter(student_id=student_obj).count()
        attendance_present = AttendanceReport.objects.filter(student_id=student_obj, status=True).count()
        attendance_absent = AttendanceReport.objects.filter(student_id=student_obj, status=False).count()

        # Get course info if available
        if student_obj.course_id:
            try:
                course_obj = Courses.objects.get(id=student_obj.course_id.id)
                total_subjects = Subjects.objects.filter(course_id=course_obj).count()
                
                # Get subject attendance data - only for student's course/department
                subject_data = Subjects.objects.filter(course_id=student_course)
                for subject in subject_data:
                    attendance = Attendance.objects.filter(subject_id=subject.id)
                    attendance_present_count = AttendanceReport.objects.filter(
                        attendance_id__in=attendance, status=True, student_id=student_obj.id).count()
                    attendance_absent_count = AttendanceReport.objects.filter(
                        attendance_id__in=attendance, status=False, student_id=student_obj.id).count()
                    subject_name.append(subject.subject_name)
                    data_present.append(attendance_present_count)
                    data_absent.append(attendance_absent_count)
            except Courses.DoesNotExist:
                # Handle case where course doesn't exist
                messages.error(request, "Your course information is incomplete. Please contact technical.")
        
        context={
            "total_attendance": total_attendance,
            "attendance_present": attendance_present,
            "attendance_absent": attendance_absent,
            "total_subjects": total_subjects,
            "subject_name": subject_name,
            "data_present": data_present,
            "data_absent": data_absent,
            "student": student_obj
        }
        return render(request, "student_template/student_home_template.html", context)
    
    except Students.DoesNotExist:
        messages.error(request, "Your student profile is not set up correctly. Please contact technical.")
        return redirect("logout_user")
    except Exception as e:
        messages.error(request, f"An error occurred: {str(e)}")
        return redirect("logout_user")


def student_view_attendance(request):
    student = Students.objects.get(technical=request.user.id) # Getting Logged in Student Data
    course = student.course_id # Getting Course Enrolled of LoggedIn Student
    # course = Courses.objects.get(id=student.course_id.id) # Getting Course Enrolled of LoggedIn Student
    subjects = Subjects.objects.filter(course_id=course) # Getting the Subjects of Course Enrolled
    context = {
        "subjects": subjects
    }
    return render(request, "student_template/student_view_attendance.html", context)


def student_view_attendance_post(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method")
        return redirect('student_view_attendance')
    else:
        # Getting all the Input Data
        subject_id = request.POST.get('subject')
        month = request.POST.get('month')
        year = request.POST.get('year')

        # Create start and end dates for the selected month
        import calendar
        start_date = datetime.date(int(year), int(month), 1)
        last_day = calendar.monthrange(int(year), int(month))[1]
        end_date = datetime.date(int(year), int(month), last_day)

        # Getting all the Subject Data based on Selected Subject
        subject_obj = Subjects.objects.get(id=subject_id)
        # Getting Logged In User Data
        user_obj = CustomUser.objects.get(id=request.user.id)
        # Getting Student Data Based on Logged in Data
        stud_obj = Students.objects.get(technical=user_obj)

        # Now Accessing Attendance Data based on the Range of Date Selected and Subject Selected
        attendance = Attendance.objects.filter(attendance_date__range=(start_date, end_date), subject_id=subject_obj)
        # Getting Attendance Report based on the attendance details obtained above
        attendance_reports = AttendanceReport.objects.filter(attendance_id__in=attendance, student_id=stud_obj)

        # for attendance_report in attendance_reports:
        #     print("Date: "+ str(attendance_report.attendance_id.attendance_date), "Status: "+ str(attendance_report.status))

        # messages.success(request, "Attendacne View Success")

        context = {
            "subject_obj": subject_obj,
            "attendance_reports": attendance_reports
        }

        return render(request, 'student_template/student_attendance_data.html', context)
       

def count_monthly_leaves(student_obj, month=None, year=None):
    """
    Count the number of CL and OD leaves taken by a student in a specific month
    """
    if month is None or year is None:
        # Use current month and year if not specified
        today = datetime.datetime.now()
        month, year = today.month, today.year
    
    # Filter leaves by month and year and leave type (CL or OD)
    leaves = LeaveReportStudent.objects.filter(
        student_id=student_obj,
        leave_type__in=['CL', 'OD'],
        leave_status=1,  # Only count approved leaves
        created_at__month=month,
        created_at__year=year
    )
    
    return leaves.count()

def student_apply_leave(request):
    try:
        student_obj = Students.objects.get(technical=request.user.id)
        leave_data = LeaveReportStudent.objects.filter(student_id=student_obj).order_by('-created_at')
        
        # Get current month and year for leave count display
        today = datetime.datetime.now()
        current_month_name = calendar.month_name[today.month]
        current_year = today.year
        
        # Count leaves taken in current month
        monthly_cl_od_count = count_monthly_leaves(student_obj)
        monthly_leave_limit = 4  # As per requirements
        can_apply_regular_leave = monthly_cl_od_count < monthly_leave_limit
        
        context = {
            "leave_data": leave_data,
            "leave_types": LeaveReportStudent.LEAVE_TYPE_CHOICES,
            "od_categories": LeaveReportStudent.OD_CATEGORY_CHOICES,
            "monthly_cl_od_count": monthly_cl_od_count,
            "monthly_leave_limit": monthly_leave_limit,
            "can_apply_regular_leave": can_apply_regular_leave,
            "current_month": current_month_name,
            "current_year": current_year
        }
        return render(request, 'student_template/student_apply_leave.html', context)
    except Exception as e:
        messages.error(request, f"An error occurred: {str(e)}")
        return redirect('student_home')

def student_apply_leave_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method")
        return redirect('student_apply_leave')
    else:
        leave_type = request.POST.get('leave_type')
        leave_start_date = request.POST.get('leave_start_date')
        leave_type = request.POST.get('leave_type')
        od_category = request.POST.get('od_category')
        leave_start_date = request.POST.get('leave_start_date')
        leave_end_date = request.POST.get('leave_end_date')
        leave_start_time = request.POST.get('leave_start_time')
        leave_end_time = request.POST.get('leave_end_time')
        leave_message = request.POST.get('leave_message')
        
        # Handle medical certificate upload if leave type is ML
        medical_certificate = None
        if leave_type == 'ML' and 'medical_certificate' in request.FILES:
            medical_certificate = request.FILES['medical_certificate']
        
        try:
            student_obj = Students.objects.get(technical=request.user.id)
            
            # Check if student has reached the monthly leave limit for CL and OD
            if leave_type in ['CL', 'OD']:
                monthly_cl_od_count = count_monthly_leaves(student_obj)
                if monthly_cl_od_count >= 4:
                    messages.error(request, "You have already used your 4 CL/OD leaves for this month. Please apply for Emergency Leave (EL) instead.")
                    
                    # Send email notification about exceeding leave limit
                    try:
                        send_leave_limit_exceeded_email(student_obj)
                    except Exception as e:
                        # Just log the error, don't prevent leave application
                        print(f"Error sending leave limit exceeded email: {str(e)}")
                    
                    return redirect('student_apply_leave')
            
            # Store in existing leave_date field for backward compatibility
            leave_date = leave_start_date
            if leave_start_date != leave_end_date:
                leave_date = f"{leave_start_date} to {leave_end_date}"
            
            # Create the leave report
            leave_report = LeaveReportStudent(
                student_id=student_obj,
                leave_type=leave_type,
                od_category=od_category,
                leave_date=leave_date,
                leave_start_date=leave_start_date,
                leave_end_date=leave_end_date,
                leave_start_time=leave_start_time if leave_start_time else None,
                leave_end_time=leave_end_time if leave_end_time else None,
                leave_message=leave_message,
                leave_status=0  # Pending status
            )
            
            # Handle medical certificate upload
            if medical_certificate:
                fs = FileSystemStorage()
                filename = fs.save(f"medical_{student_obj.id}_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}.pdf", medical_certificate)
                leave_report.medical_certificate = fs.url(filename)
            
            leave_report.save()
            
            # Send email notification about leave application
            try:
                send_leave_application_email(student_obj, leave_report)
            except Exception as e:
                # Just log the error, don't prevent leave application
                print(f"Error sending leave application email: {str(e)}")
            
            messages.success(request, f"Applied for {dict(LeaveReportStudent.LEAVE_TYPE_CHOICES)[leave_type]}.")
            return redirect('student_apply_leave')
        except Exception as e:
            messages.error(request, f"Failed to Apply Leave: {str(e)}")
            return redirect('student_apply_leave')


def student_feedback(request):
    student_obj = Students.objects.get(technical=request.user.id)
    feedback_data = FeedBackStudent.objects.filter(student_id=student_obj)
    context = {
        "feedback_data": feedback_data
    }
    return render(request, 'student_template/student_feedback.html', context)


def student_feedback_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method.")
        return redirect('student_feedback')
    else:
        feedback = request.POST.get('feedback_message')
        student_obj = Students.objects.get(technical=request.user.id)

        try:
            add_feedback = FeedBackStudent(student_id=student_obj, feedback=feedback, feedback_reply="")
            add_feedback.save()
            messages.success(request, "Feedback Sent.")
            return redirect('student_feedback')
        except:
            messages.error(request, "Failed to Send Feedback.")
            return redirect('student_feedback')


def student_profile(request):
    user = CustomUser.objects.get(id=request.user.id)
    student = Students.objects.get(technical=user)

    context={
        "user": user,
        "student": student
    }
    return render(request, 'student_template/student_profile.html', context)


def student_profile_update(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method!")
        return redirect('student_profile')
    else:
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password = request.POST.get('password')
        address = request.POST.get('address')

        try:
            customuser = CustomUser.objects.get(id=request.user.id)
            customuser.first_name = first_name
            customuser.last_name = last_name
            if password != None and password != "":
                customuser.set_password(password)
            customuser.save()

            student = Students.objects.get(technical=customuser.id)
            student.address = address
            student.save()
            
            messages.success(request, "Profile Updated Successfully")
            return redirect('student_profile')
        except:
            messages.error(request, "Failed to Update Profile")
            return redirect('student_profile')


def student_view_result(request):
    student = Students.objects.get(technical=request.user.id)
    student_result = StudentResult.objects.filter(student_id=student.id)
    context = {
        "student_result": student_result,
    }
    return render(request, "student_template/student_view_result.html", context)


def student_view_holiday_calendar(request):
    import calendar
    from datetime import datetime
    
    # Get current year and month
    now = datetime.now()
    year = int(request.GET.get('year', now.year))
    month = int(request.GET.get('month', now.month))
    
    # Get calendar data
    cal = calendar.monthcalendar(year, month)
    month_name = calendar.month_name[month]
    
    # Get holidays for this month
    holidays = Holiday.objects.filter(
        date__year=year, 
        date__month=month,
        is_active=True
    ).order_by('date')
    
    # Create a lookup dict of holidays by day
    holiday_dict = {}
    for holiday in holidays:
        day = holiday.date.day
        holiday_dict[day] = {
            'name': holiday.name,
            'description': holiday.description
        }
    
    # Get next and previous month/year for navigation
    prev_month = month - 1
    prev_year = year
    if prev_month == 0:
        prev_month = 12
        prev_year = year - 1
        
    next_month = month + 1
    next_year = year
    if next_month == 13:
        next_month = 1
        next_year = year + 1
    
    context = {
        'calendar': cal,
        'month': month,
        'month_name': month_name,
        'year': year,
        'holidays': holiday_dict,
        'prev_month': prev_month,
        'prev_year': prev_year,
        'next_month': next_month,
        'next_year': next_year,
        'current_month': now.month,
        'current_year': now.year,
    }
    
    return render(request, "student_template/holiday_calendar.html", context)
