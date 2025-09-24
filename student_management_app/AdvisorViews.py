from django.shortcuts import render, redirect
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.contrib import messages
from django.core.files.storage import FileSystemStorage #To upload Profile Picture
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.core import serializers
import json
from student_management_app.models import CustomUser, Advisors, Courses, Subjects, Students, SessionYearModel, FeedBackStudent, FeedBackAdvisors, LeaveReportStudent, LeaveReportAdvisor, Attendance, AttendanceReport, NotificationStudent, NotificationAdvisors
from .forms import AddStudentForm, EditStudentForm
from student_management_app.utils import send_leave_status_update_email

from student_management_app.models import CustomUser, Advisors, Courses, Subjects, Students, SessionYearModel, Attendance, AttendanceReport, LeaveReportAdvisor, FeedBackAdvisors, StudentResult


def advisor_home(request):
    # Get advisor department
    try:
        advisor = Advisors.objects.get(technical=request.user)
        advisor_department = advisor.department
    except Advisors.DoesNotExist:
        # Create advisor record if it doesn't exist
        advisor = Advisors.objects.create(technical=request.user, address="", department=None)
        advisor_department = None

    # Fetching Students from same department only
    if advisor_department:
        students_count = Students.objects.filter(course_id=advisor_department).count()
        subjects = Subjects.objects.filter(advisor_id=request.user.id, course_id=advisor_department)
    else:
        students_count = Students.objects.count()
        subjects = Subjects.objects.filter(advisor_id=request.user.id)
    
    course_id_list = []
    for subject in subjects:
        course = Courses.objects.get(id=subject.course_id.id)
        course_id_list.append(course.id)
    
    final_course = []
    # Removing Duplicate Course Id
    for course_id in course_id_list:
        if course_id not in final_course:
            final_course.append(course_id)
    
    # Use department-filtered students count
    subject_count = subjects.count()

    # Fetch All Attendance Count
    attendance_count = Attendance.objects.filter(subject_id__in=subjects).count()
    # Fetch All Approve Leave
    leave_count = LeaveReportAdvisor.objects.filter(advisor_id=advisor.id, leave_status=1).count()

    #Fetch Attendance Data by Subjects
    subject_list = []
    attendance_list = []
    for subject in subjects:
        attendance_count1 = Attendance.objects.filter(subject_id=subject.id).count()
        subject_list.append(subject.subject_name)
        attendance_list.append(attendance_count1)

    # Filter students by department
    if advisor_department:
        students_attendance = Students.objects.filter(course_id=advisor_department)
    else:
        students_attendance = Students.objects.filter(course_id__in=final_course)
    student_list = []
    student_list_attendance_present = []
    student_list_attendance_absent = []
    for student in students_attendance:
        attendance_present_count = AttendanceReport.objects.filter(status=True, student_id=student.id).count()
        attendance_absent_count = AttendanceReport.objects.filter(status=False, student_id=student.id).count()
        student_list.append(student.technical.first_name+" "+ student.technical.last_name)
        student_list_attendance_present.append(attendance_present_count)
        student_list_attendance_absent.append(attendance_absent_count)

    context={
        "students_count": students_count,
        "attendance_count": attendance_count,
        "leave_count": leave_count,
        "subject_count": subject_count,
        "subject_list": subject_list,
        "attendance_list": attendance_list,
        "student_list": student_list,
        "attendance_present_list": student_list_attendance_present,
        "attendance_absent_list": student_list_attendance_absent
    }
    return render(request, "advisor_template/advisor_home_template.html", context)



def advisor_take_attendance(request):
    # Show all subjects assigned to this advisor regardless of department filtering
    # The department filtering should be applied to students, not subjects
    subjects = Subjects.objects.filter(advisor_id=request.user.id)
    
    session_years = SessionYearModel.objects.all()
    context = {
        "subjects": subjects,
        "session_years": session_years
    }
    return render(request, "advisor_template/take_attendance_template.html", context)



def advisor_apply_leave(request):
    try:
        advisor_obj = Advisors.objects.get(technical=request.user.id)
    except Advisors.DoesNotExist:
        advisor_obj = Advisors.objects.create(technical=request.user, address="", department=None)
    
    leave_data = LeaveReportAdvisor.objects.filter(advisor_id=advisor_obj)
    context = {
        "leave_data": leave_data
    }
    return render(request, "advisor_template/advisor_apply_leave_template.html", context)


def advisor_apply_leave_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method")
        return redirect('advisor_apply_leave')
    else:
        leave_start_date = request.POST.get('leave_start_date')
        leave_end_date = request.POST.get('leave_end_date')
        leave_start_time = request.POST.get('leave_start_time')
        leave_end_time = request.POST.get('leave_end_time')
        leave_message = request.POST.get('leave_message')

        try:
            advisor_obj = Advisors.objects.get(technical=request.user.id)
        except Advisors.DoesNotExist:
            advisor_obj = Advisors.objects.create(technical=request.user, address="", department=None)
        try:
            # Create leave date string for display
            if leave_start_date == leave_end_date:
                leave_date = leave_start_date
            else:
                leave_date = f"{leave_start_date} to {leave_end_date}"
            
            leave_report = LeaveReportAdvisor(
                advisor_id=advisor_obj, 
                leave_date=leave_date,
                leave_start_date=leave_start_date,
                leave_end_date=leave_end_date,
                leave_start_time=leave_start_time if leave_start_time else None,
                leave_end_time=leave_end_time if leave_end_time else None,
                leave_message=leave_message, 
                leave_status=0
            )
            leave_report.save()
            messages.success(request, "Applied for Leave.")
            return redirect('advisor_apply_leave')
        except:
            messages.error(request, "Failed to Apply Leave")
            return redirect('advisor_apply_leave')


def advisor_feedback(request):
    try:
        advisor_obj = Advisors.objects.get(technical=request.user.id)
    except Advisors.DoesNotExist:
        advisor_obj = Advisors.objects.create(technical=request.user, address="", department=None)
    feedback_data = FeedBackAdvisors.objects.filter(advisor_id=advisor_obj)
    context = {
        "feedback_data":feedback_data
    }
    return render(request, "advisor_template/advisor_feedback_template.html", context)


def advisor_feedback_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method.")
        return redirect('advisor_feedback')
    else:
        feedback = request.POST.get('feedback_message')
        try:
            advisor_obj = Advisors.objects.get(technical=request.user.id)
        except Advisors.DoesNotExist:
            advisor_obj = Advisors.objects.create(technical=request.user, address="", department=None)

        try:
            add_feedback = FeedBackAdvisors(advisor_id=advisor_obj, feedback=feedback, feedback_reply="")
            add_feedback.save()
            messages.success(request, "Feedback Sent.")
            return redirect('advisor_feedback')
        except:
            messages.error(request, "Failed to Send Feedback.")
            return redirect('advisor_feedback')


# WE don't need csrf_token when using Ajax
@csrf_exempt
def get_students(request):
    # Getting Values from Ajax POST 'Fetch Student'
    subject_id = request.POST.get("subject")
    session_year = request.POST.get("session_year")

    # Students enroll to Course, Course has Subjects
    # Getting all data from subject model based on subject_id
    subject_model = Subjects.objects.get(id=subject_id)

    session_model = SessionYearModel.objects.get(id=session_year)

    # Filter students by advisor department
    try:
        advisor = Advisors.objects.get(technical=request.user)
        if advisor.department:
            students = Students.objects.filter(course_id=advisor.department, session_year_id=session_model)
        else:
            students = Students.objects.filter(course_id=subject_model.course_id, session_year_id=session_model)
    except:
        students = Students.objects.filter(course_id=subject_model.course_id, session_year_id=session_model)

    # Only Passing Student Id and Student Name Only
    list_data = []

    for student in students:
        data_small={"id":student.technical.id, "name":student.technical.first_name+" "+student.technical.last_name}
        list_data.append(data_small)

    return JsonResponse(json.dumps(list_data), content_type="application/json", safe=False)




@csrf_exempt
def save_attendance_data(request):
    # Get Values from Advisor Take Attendance form via AJAX (JavaScript)
    # Use getlist to access HTML Array/List Input Data
    student_ids = request.POST.get("student_ids")
    subject_id = request.POST.get("subject_id")
    attendance_date = request.POST.get("attendance_date")
    session_year_id = request.POST.get("session_year_id")

    subject_model = Subjects.objects.get(id=subject_id)
    session_year_model = SessionYearModel.objects.get(id=session_year_id)

    json_student = json.loads(student_ids)
    # print(dict_student[0]['id'])

    # print(student_ids)
    try:
        # First Attendance Data is Saved on Attendance Model
        attendance = Attendance(subject_id=subject_model, attendance_date=attendance_date, session_year_id=session_year_model)
        attendance.save()

        for stud in json_student:
            # Attendance of Individual Student saved on AttendanceReport Model
            student = Students.objects.get(technical=stud['id'])
            attendance_report = AttendanceReport(student_id=student, attendance_id=attendance, status=stud['status'])
            attendance_report.save()
        return HttpResponse("OK")
    except:
        return HttpResponse("Error")




def advisor_update_attendance(request):
    subjects = Subjects.objects.filter(advisor_id=request.user.id)
    session_years = SessionYearModel.objects.all()
    context = {
        "subjects": subjects,
        "session_years": session_years
    }
    return render(request, "advisor_template/update_attendance_template.html", context)

@csrf_exempt
def get_attendance_dates(request):
    

    # Getting Values from Ajax POST 'Fetch Student'
    subject_id = request.POST.get("subject")
    session_year = request.POST.get("session_year_id")

    # Students enroll to Course, Course has Subjects
    # Getting all data from subject model based on subject_id
    subject_model = Subjects.objects.get(id=subject_id)

    session_model = SessionYearModel.objects.get(id=session_year)

    # students = Students.objects.filter(course_id=subject_model.course_id, session_year_id=session_model)
    attendance = Attendance.objects.filter(subject_id=subject_model, session_year_id=session_model)

    # Only Passing Student Id and Student Name Only
    list_data = []

    for attendance_single in attendance:
        data_small={"id":attendance_single.id, "attendance_date":str(attendance_single.attendance_date), "session_year_id":attendance_single.session_year_id.id}
        list_data.append(data_small)

    return JsonResponse(json.dumps(list_data), content_type="application/json", safe=False)


@csrf_exempt
def get_attendance_student(request):
    # Getting Values from Ajax POST 'Fetch Student'
    attendance_date = request.POST.get('attendance_date')
    attendance = Attendance.objects.get(id=attendance_date)

    attendance_data = AttendanceReport.objects.filter(attendance_id=attendance)
    # Only Passing Student Id and Student Name Only
    list_data = []

    for student in attendance_data:
        data_small={"id":student.student_id.technical.id, "name":student.student_id.technical.first_name+" "+student.student_id.technical.last_name, "status":student.status}
        list_data.append(data_small)

    return JsonResponse(json.dumps(list_data), content_type="application/json", safe=False)


@csrf_exempt
def update_attendance_data(request):
    student_ids = request.POST.get("student_ids")

    attendance_date = request.POST.get("attendance_date")
    attendance = Attendance.objects.get(id=attendance_date)

    json_student = json.loads(student_ids)

    try:
        
        for stud in json_student:
            # Attendance of Individual Student saved on AttendanceReport Model
            student = Students.objects.get(technical=stud['id'])

            attendance_report = AttendanceReport.objects.get(student_id=student, attendance_id=attendance)
            attendance_report.status=stud['status']

            attendance_report.save()
        return HttpResponse("OK")
    except:
        return HttpResponse("Error")


def advisor_profile(request):
    user = CustomUser.objects.get(id=request.user.id)
    advisor = Advisors.objects.get(technical=user)

    context={
        "user": user,
        "advisor": advisor
    }
    return render(request, 'advisor_template/advisor_profile.html', context)


def advisor_profile_update(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method!")
        return redirect('advisor_profile')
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

            advisor = Advisors.objects.get(technical=customuser.id)
            advisor.address = address
            advisor.save()

            messages.success(request, "Profile Updated Successfully")
            return redirect('advisor_profile')
        except:
            messages.error(request, "Failed to Update Profile")
            return redirect('advisor_profile')



def advisor_add_result(request):
    subjects = Subjects.objects.filter(advisor_id=request.user.id)
    session_years = SessionYearModel.objects.all()
    context = {
        "subjects": subjects,
        "session_years": session_years,
    }
    return render(request, "advisor_template/add_result_template.html", context)


def advisor_add_result_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method")
        return redirect('advisor_add_result')
    else:
        student_technical_id = request.POST.get('student_list')
        assignment_marks = request.POST.get('assignment_marks')
        exam_marks = request.POST.get('exam_marks')
        assignment_total_marks = request.POST.get('assignment_total_marks')
        exam_total_marks = request.POST.get('exam_total_marks')
        subject_id = request.POST.get('subject')

        student_obj = Students.objects.get(technical=student_technical_id)
        subject_obj = Subjects.objects.get(id=subject_id)

        try:
            # Check if Students Result Already Exists or not
            check_exist = StudentResult.objects.filter(subject_id=subject_obj, student_id=student_obj).exists()
            if check_exist:
                result = StudentResult.objects.get(subject_id=subject_obj, student_id=student_obj)
                result.subject_assignment_marks = assignment_marks
                result.subject_exam_marks = exam_marks
                result.subject_assignment_total_marks = assignment_total_marks
                result.subject_exam_total_marks = exam_total_marks
                result.save()
                messages.success(request, "Result Updated Successfully!")
                return redirect('advisor_add_result')
            else:
                result = StudentResult(
                    student_id=student_obj, 
                    subject_id=subject_obj, 
                    subject_exam_marks=exam_marks, 
                    subject_assignment_marks=assignment_marks,
                    subject_exam_total_marks=exam_total_marks,
                    subject_assignment_total_marks=assignment_total_marks
                )
                result.save()
                messages.success(request, "Result Added Successfully!")
                return redirect('advisor_add_result')
        except:
            messages.error(request, "Failed to Add Result!")
            return redirect('advisor_add_result')
        
def student_leave_view(request):
    # Get the advisor object
    advisor = Advisors.objects.get(technical=request.user.id)
    
    # Get all subjects taught by this advisor
    subjects = Subjects.objects.filter(advisor_id=request.user.id)
    
    # Get all course IDs for these subjects
    course_id_list = []
    for subject in subjects:
        course = Courses.objects.get(id=subject.course_id.id)
        course_id_list.append(course.id)
    
    # Remove duplicate course IDs
    final_course = []
    for course_id in course_id_list:
        if course_id not in final_course:
            final_course.append(course_id)
    
    # Get students filtered by advisor department
    try:
        advisor = Advisors.objects.get(technical=request.user)
        if advisor.department:
            students = Students.objects.filter(course_id=advisor.department)
        else:
            students = Students.objects.filter(course_id__in=final_course)
    except:
        students = Students.objects.filter(course_id__in=final_course)
    
    # Get leave reports for these students, ordered by most recent first
    leaves = LeaveReportStudent.objects.filter(student_id__in=students).order_by('-created_at')
    
    context = {
        "leaves": leaves,
        "leave_types": LeaveReportStudent.LEAVE_TYPE_CHOICES,
        "od_categories": LeaveReportStudent.OD_CATEGORY_CHOICES
    }
    return render(request, 'advisor_template/student_leave_view.html', context)

def student_leave_approve(request, leave_id):
    try:
        leave = LeaveReportStudent.objects.get(id=leave_id)
        
        # Check if this is a medical leave without certificate
        if leave.leave_type == 'ML' and not leave.medical_certificate:
            messages.warning(request, "Cannot approve medical leave without proper documentation. Please ask the student to upload medical certificate.")
            return redirect('student_leave_view')
        
        leave.leave_status = 1
        leave.save()
        
        # Send notification to student
        student = leave.student_id
        
        # Create in-app notification
        try:
            leave_type_display = dict(LeaveReportStudent.LEAVE_TYPE_CHOICES)[leave.leave_type]
            notification = NotificationStudent(
                student_id=student,
                message=f"Your {leave_type_display} request from {leave.leave_start_date} to {leave.leave_end_date} has been approved."
            )
            notification.save()
        except Exception as e:
            messages.warning(request, f"Notification could not be sent: {str(e)}")
        
        # Send email notification about leave status update
        try:
            send_leave_status_update_email(student, leave, 1)  # 1 for approved
            messages.success(request, "Leave approved successfully and notification sent to student.")
        except Exception as e:
            # Just log the error, don't prevent approval
            print(f"Error sending leave status update email: {str(e)}")
            messages.success(request, "Leave approved successfully, but email notification failed.")
        
        return redirect('student_leave_view')
    except Exception as e:
        messages.error(request, f"Error approving leave: {str(e)}")
        return redirect('student_leave_view')

def student_leave_reject(request, leave_id):
    try:
        leave = LeaveReportStudent.objects.get(id=leave_id)
        leave.leave_status = 2
        leave.save()
        
        # Send notification to student
        student = leave.student_id
        
        # Create in-app notification
        try:
            leave_type_display = dict(LeaveReportStudent.LEAVE_TYPE_CHOICES)[leave.leave_type]
            notification = NotificationStudent(
                student_id=student,
                message=f"Your {leave_type_display} request from {leave.leave_start_date} to {leave.leave_end_date} has been rejected."
            )
            notification.save()
        except Exception as e:
            messages.warning(request, f"Notification could not be sent: {str(e)}")
        
        # Send email notification about leave status update
        try:
            send_leave_status_update_email(student, leave, 2)  # 2 for rejected
            messages.success(request, "Leave rejected successfully and notification sent to student.")
        except Exception as e:
            # Just log the error, don't prevent rejection
            print(f"Error sending leave status update email: {str(e)}")
            messages.success(request, "Leave rejected successfully, but email notification failed.")
        
        return redirect('student_leave_view')
    except Exception as e:
        messages.error(request, f"Error rejecting leave: {str(e)}")
        return redirect('student_leave_view')
