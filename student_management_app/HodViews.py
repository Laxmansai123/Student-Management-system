from django.shortcuts import render, redirect
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.contrib import messages
from django.core.files.storage import FileSystemStorage #To upload Profile Picture
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.core import serializers
import json
from .models import Students
from student_management_app.models import CustomUser, Advisors, Courses, Subjects, Students, SessionYearModel, FeedBackStudent, FeedBackAdvisors, LeaveReportStudent, LeaveReportAdvisor, Attendance, AttendanceReport, Holiday
from .forms import AddStudentForm, EditStudentForm


def technical_home(request):
    all_student_count = Students.objects.all().count()
    subject_count = Subjects.objects.all().count()
    course_count = Courses.objects.all().count()
    advisor_count = Advisors.objects.all().count()

    # Total Subjects and students in Each Course
    course_all = Courses.objects.all()
    course_name_list = []
    subject_count_list = []
    student_count_list_in_course = []

    for course in course_all:
        subjects = Subjects.objects.filter(course_id=course.id).count()
        students = Students.objects.filter(course_id=course.id).count()
        course_name_list.append(course.course_name)
        subject_count_list.append(subjects)
        student_count_list_in_course.append(students)
    
    subject_all = Subjects.objects.all()
    subject_list = []
    student_count_list_in_subject = []
    for subject in subject_all:
        course = Courses.objects.get(id=subject.course_id.id)
        student_count = Students.objects.filter(course_id=course.id).count()
        subject_list.append(subject.subject_name)
        student_count_list_in_subject.append(student_count)
    
    # For Students
    student_attendance_present_list=[]
    student_attendance_leave_list=[]
    student_name_list=[]

    students = Students.objects.all()
    for student in students:
        attendance = AttendanceReport.objects.filter(student_id=student.id, status=True).count()
        absent = AttendanceReport.objects.filter(student_id=student.id, status=False).count()
        leaves = LeaveReportStudent.objects.filter(student_id=student.id, leave_status=1).count()
        student_attendance_present_list.append(attendance)
        student_attendance_leave_list.append(leaves+absent)
        student_name_list.append(student.technical.first_name+" "+ student.technical.last_name)


    context={
        "all_student_count": all_student_count,
        "subject_count": subject_count,
        "course_count": course_count,
        "advisor_count": advisor_count,
        "course_name_list": course_name_list,
        "subject_count_list": subject_count_list,
        "student_count_list_in_course": student_count_list_in_course,
        "subject_list": subject_list,
        "student_count_list_in_subject": student_count_list_in_subject,
        "student_attendance_present_list": student_attendance_present_list,
        "student_attendance_leave_list": student_attendance_leave_list,
        "student_name_list": student_name_list,
    }
    return render(request, "hod_template/home_content.html", context)


def add_advisor(request):
    courses = Courses.objects.all()
    context = {
        "courses": courses
    }
    return render(request, "hod_template/add_advisor_template.html", context)


def add_advisor_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method ")
        return redirect('add_advisor')
    else:
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        address = request.POST.get('address')
        department_id = request.POST.get('department')

        try:
            user = CustomUser.objects.create_user(username=username, password=password, email=email, first_name=first_name, last_name=last_name, user_type=2)
            
            # Update the automatically created Advisor object with additional details
            advisor = Advisors.objects.get(technical=user)
            advisor.address = address
            
            # Set department if provided
            if department_id:
                advisor.department = Courses.objects.get(id=department_id)
            
            advisor.save()
            
            messages.success(request, "Advisor Added Successfully!")
            return redirect('add_advisor')
        except Exception as e:
            messages.error(request, f"Failed to Add Advisor: {str(e)}")
            return redirect('add_advisor')


def manage_advisor(request):
    advisors = Advisors.objects.all()
    context = {
        "advisors": advisors
    }
    return render(request, "hod_template/manage_advisor_template.html", context)


def edit_advisor(request, advisor_id):
    advisor = Advisors.objects.get(technical=advisor_id)

    context = {
        "advisor": advisor,
        "id": advisor_id
    }
    return render(request, "hod_template/edit_advisor_template.html", context)


def edit_advisor_save(request):
    if request.method != "POST":
        return HttpResponse("<h2>Method Not Allowed</h2>")
    else:
        advisor_id = request.POST.get('advisor_id')
        username = request.POST.get('username')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        address = request.POST.get('address')

        try:
            # INSERTING into Customuser Model
            user = CustomUser.objects.get(id=advisor_id)
            user.first_name = first_name
            user.last_name = last_name
            user.email = email
            user.username = username
            user.save()
            
            # INSERTING into Advisor Model
            advisor_model = Advisors.objects.get(technical=advisor_id)
            advisor_model.address = address
            advisor_model.save()

            messages.success(request, "Advisor Updated Successfully.")
            return redirect('/edit_advisor/'+advisor_id)

        except:
            messages.error(request, "Failed to Update Advisor.")
            return redirect('/edit_advisor/'+advisor_id)



def delete_advisor(request, advisor_id):
    advisor = Advisors.objects.get(technical=advisor_id)
    try:
        advisor.delete()
        messages.success(request, "Advisor Deleted Successfully.")
        return redirect('manage_advisor')
    except:
        messages.error(request, "Failed to Delete Advisor.")
        return redirect('manage_advisor')




def add_course(request):
    return render(request, "hod_template/add_course_template.html")


def add_course_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method!")
        return redirect('add_course')
    else:
        course = request.POST.get('course')
        try:
            course_model = Courses(course_name=course)
            course_model.save()
            messages.success(request, "Course Added Successfully!")
            return redirect('add_course')
        except:
            messages.error(request, "Failed to Add Course!")
            return redirect('add_course')


def manage_course(request):
    courses = Courses.objects.all()
    context = {
        "courses": courses
    }
    return render(request, 'hod_template/manage_course_template.html', context)


def edit_course(request, course_id):
    course = Courses.objects.get(id=course_id)
    context = {
        "course": course,
        "id": course_id
    }
    return render(request, 'hod_template/edit_course_template.html', context)


def edit_course_save(request):
    if request.method != "POST":
        HttpResponse("Invalid Method")
    else:
        course_id = request.POST.get('course_id')
        course_name = request.POST.get('course')

        try:
            course = Courses.objects.get(id=course_id)
            course.course_name = course_name
            course.save()

            messages.success(request, "Course Updated Successfully.")
            return redirect('/edit_course/'+course_id)

        except:
            messages.error(request, "Failed to Update Course.")
            return redirect('/edit_course/'+course_id)


def delete_course(request, course_id):
    course = Courses.objects.get(id=course_id)
    try:
        course.delete()
        messages.success(request, "Course Deleted Successfully.")
        return redirect('manage_course')
    except:
        messages.error(request, "Failed to Delete Course.")
        return redirect('manage_course')





def add_student(request):
    form = AddStudentForm()
    context = {
        "form": form
    }
    return render(request, 'hod_template/add_student_template.html', context)




@csrf_exempt
def add_student_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method")
        return redirect('add_student')
    else:
        form = AddStudentForm(request.POST, request.FILES)

        if form.is_valid():
            first_name = form.cleaned_data['first_name']
            last_name = form.cleaned_data['last_name']
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            address = form.cleaned_data['address']
            course_id = form.cleaned_data['course_id']
            session_year_id = form.cleaned_data['session_year_id']
            gender = form.cleaned_data['gender']

            # Getting Profile Pic first
            # First Check whether the file is selected or not
            # Upload only if file is selected
            if len(request.FILES) != 0:
                profile_pic = request.FILES['profile_pic']
                fs = FileSystemStorage()
                filename = fs.save(profile_pic.name, profile_pic)
                profile_pic_url = fs.url(filename)
            else:
                profile_pic_url = None

            try:
                # Create the user with student type (3)
                user = CustomUser.objects.create_user(
                    username=username, 
                    password=password, 
                    email=email, 
                    first_name=first_name, 
                    last_name=last_name, 
                    user_type=3
                )
                
                # Allow time for signal to create student
                import time
                time.sleep(0.5)
                
                # Get the course object
                course_obj = Courses.objects.get(id=course_id)
                
                # Get the selected session year
                session_year_obj = SessionYearModel.objects.get(id=session_year_id)
                
                # Update the student details
                student = Students.objects.get(technical=user)
                student.address = address
                student.course_id = course_obj
                student.session_year_id = session_year_obj
                student.gender = gender
                if profile_pic_url:
                    student.profile_pic = profile_pic_url
                student.save()
                
                messages.success(request, "Student Added Successfully!")
                return redirect('add_student')
            except Exception as e:
                # Delete the user if student creation fails
                if 'user' in locals():
                    user.delete()
                messages.error(request, f"Failed to Add Student! Error: {str(e)}")
                return redirect('add_student')
        else:
            error_message = "Form is not valid! "
            for field, errors in form.errors.items():
                error_message += f"{field}: {', '.join(errors)} | "
            messages.error(request, error_message)
            return redirect('add_student')
        
@csrf_exempt
def check_email_exist(request):
    email = request.POST.get('email')
    try:
        user = CustomUser.objects.filter(email=email).exists()
        return JsonResponse({'exists': user})
    except:
        return JsonResponse({'exists': False})

@csrf_exempt
def check_username_exist(request):
    username = request.POST.get('username')
    try:
        user = CustomUser.objects.filter(username=username).exists()
        return JsonResponse({'exists': user})
    except:
        return JsonResponse({'exists': False})


def manage_student(request):
    students = Students.objects.all()
    context = {
        "students": students
    }
    return render(request, 'hod_template/manage_student_template.html', context)


def edit_student(request, student_id):
    # Adding Student ID into Session Variable
    request.session['student_id'] = student_id

    student = Students.objects.get(technical=student_id)
    form = EditStudentForm()
    # Filling the form with Data from Database
    form.fields['email'].initial = student.technical.email
    form.fields['username'].initial = student.technical.username
    form.fields['first_name'].initial = student.technical.first_name
    form.fields['last_name'].initial = student.technical.last_name
    form.fields['address'].initial = student.address
    form.fields['course_id'].initial = student.course_id.id
    form.fields['gender'].initial = student.gender
    form.fields['session_year_id'].initial = student.session_year_id.id

    context = {
        "id": student_id,
        "username": student.technical.username,
        "form": form
    }
    return render(request, "hod_template/edit_student_template.html", context)


def edit_student_save(request):
    if request.method != "POST":
        return HttpResponse("Invalid Method!")
    else:
        student_id = request.session.get('student_id')
        if student_id == None:
            return redirect('/manage_student')

        form = EditStudentForm(request.POST, request.FILES)
        if form.is_valid():
            email = form.cleaned_data['email']
            username = form.cleaned_data['username']
            first_name = form.cleaned_data['first_name']
            last_name = form.cleaned_data['last_name']
            address = form.cleaned_data['address']
            course_id = form.cleaned_data['course_id']
            gender = form.cleaned_data['gender']
            session_year_id = form.cleaned_data['session_year_id']

            # Getting Profile Pic first
            # First Check whether the file is selected or not
            # Upload only if file is selected
            if len(request.FILES) != 0:
                profile_pic = request.FILES['profile_pic']
                fs = FileSystemStorage()
                filename = fs.save(profile_pic.name, profile_pic)
                profile_pic_url = fs.url(filename)
            else:
                profile_pic_url = None

            try:
                # First Update into Custom User Model
                user = CustomUser.objects.get(id=student_id)
                user.first_name = first_name
                user.last_name = last_name
                user.email = email
                user.username = username
                user.save()

                # Then Update Students Table
                student_model = Students.objects.get(technical=student_id)
                student_model.address = address

                course = Courses.objects.get(id=course_id)
                student_model.course_id = course

                session_year_obj = SessionYearModel.objects.get(id=session_year_id)
                student_model.session_year_id = session_year_obj

                student_model.gender = gender
                if profile_pic_url != None:
                    student_model.profile_pic = profile_pic_url
                student_model.save()
                # Delete student_id SESSION after the data is updated
                del request.session['student_id']

                messages.success(request, "Student Updated Successfully!")
                return redirect('/edit_student/'+student_id)
            except:
                messages.success(request, "Failed to Uupdate Student.")
                return redirect('/edit_student/'+student_id)
        else:
            return redirect('/edit_student/'+student_id)


def delete_student(request, student_id):
    student = Students.objects.get(technical=student_id)
    try:
        student.delete()
        messages.success(request, "Student Deleted Successfully.")
        return redirect('manage_student')
    except:
        messages.error(request, "Failed to Delete Student.")
        return redirect('manage_student')


def add_subject(request):
    courses = Courses.objects.all()
    advisors = CustomUser.objects.filter(user_type='2')
    context = {
        "courses": courses,
        "advisors": advisors
    }
    return render(request, 'hod_template/add_subject_template.html', context)



def add_subject_save(request):
    if request.method != "POST":
        messages.error(request, "Method Not Allowed!")
        return redirect('add_subject')
    else:
        subject_name = request.POST.get('subject')

        course_id = request.POST.get('course')
        course = Courses.objects.get(id=course_id)
        
        advisor_id = request.POST.get('advisor')
        advisor = CustomUser.objects.get(id=advisor_id)

        try:
            subject = Subjects(subject_name=subject_name, course_id=course, advisor_id=advisor)
            subject.save()
            messages.success(request, "Subject Added Successfully!")
            return redirect('add_subject')
        except:
            messages.error(request, "Failed to Add Subject!")
            return redirect('add_subject')


def manage_subject(request):
    subjects = Subjects.objects.all()
    context = {
        "subjects": subjects
    }
    return render(request, 'hod_template/manage_subject_template.html', context)


def edit_subject(request, subject_id):
    subject = Subjects.objects.get(id=subject_id)
    courses = Courses.objects.all()
    advisors = CustomUser.objects.filter(user_type='2')
    context = {
        "subject": subject,
        "courses": courses,
        "advisors": advisors,
        "id": subject_id
    }
    return render(request, 'hod_template/edit_subject_template.html', context)


def edit_subject_save(request):
    if request.method != "POST":
        HttpResponse("Invalid Method.")
    else:
        subject_id = request.POST.get('subject_id')
        subject_name = request.POST.get('subject')
        course_id = request.POST.get('course')
        advisor_id = request.POST.get('advisor')

        try:
            subject = Subjects.objects.get(id=subject_id)
            subject.subject_name = subject_name

            course = Courses.objects.get(id=course_id)
            subject.course_id = course

            advisor = CustomUser.objects.get(id=advisor_id)
            subject.advisor_id = advisor
            
            subject.save()

            messages.success(request, "Subject Updated Successfully.")
            # return redirect('/edit_subject/'+subject_id)
            return HttpResponseRedirect(reverse("edit_subject", kwargs={"subject_id":subject_id}))

        except:
            messages.error(request, "Failed to Update Subject.")
            return HttpResponseRedirect(reverse("edit_subject", kwargs={"subject_id":subject_id}))
            # return redirect('/edit_subject/'+subject_id)



def delete_subject(request, subject_id):
    subject = Subjects.objects.get(id=subject_id)
    try:
        subject.delete()
        messages.success(request, "Subject Deleted Successfully.")
        return redirect('manage_subject')
    except:
        messages.error(request, "Failed to Delete Subject.")
        return redirect('manage_subject')


@csrf_exempt
def check_email_exist(request):
    email = request.POST.get("email")
    user_obj = CustomUser.objects.filter(email=email).exists()
    if user_obj:
        return HttpResponse(True)
    else:
        return HttpResponse(False)


@csrf_exempt
def check_username_exist(request):
    username = request.POST.get("username")
    user_obj = CustomUser.objects.filter(username=username).exists()
    if user_obj:
        return HttpResponse(True)
    else:
        return HttpResponse(False)



def student_feedback_message(request):
    feedbacks = FeedBackStudent.objects.all()
    context = {
        "feedbacks": feedbacks
    }
    return render(request, 'hod_template/student_feedback_template.html', context)


@csrf_exempt
def student_feedback_message_reply(request):
    feedback_id = request.POST.get('id')
    feedback_reply = request.POST.get('reply')

    try:
        feedback = FeedBackStudent.objects.get(id=feedback_id)
        feedback.feedback_reply = feedback_reply
        feedback.save()
        return HttpResponse("True")

    except:
        return HttpResponse("False")


def advisor_feedback_message(request):
    feedbacks = FeedBackAdvisors.objects.all()
    context = {
        "feedbacks": feedbacks
    }
    return render(request, 'hod_template/advisor_feedback_template.html', context)


@csrf_exempt
def advisor_feedback_message_reply(request):
    feedback_id = request.POST.get('id')
    feedback_reply = request.POST.get('reply')

    try:
        feedback = FeedBackAdvisors.objects.get(id=feedback_id)
        feedback.feedback_reply = feedback_reply
        feedback.save()
        return HttpResponse("True")

    except:
        return HttpResponse("False")


def student_leave_view(request):
    leaves = LeaveReportStudent.objects.all()
    context = {
        "leaves": leaves
    }
    return render(request, 'hod_template/student_leave_view.html', context)

def student_leave_approve(request, leave_id):
    leave = LeaveReportStudent.objects.get(id=leave_id)
    leave.leave_status = 1
    leave.save()
    return redirect('student_leave_view')


def student_leave_reject(request, leave_id):
    leave = LeaveReportStudent.objects.get(id=leave_id)
    leave.leave_status = 2
    leave.save()
    return redirect('student_leave_view')


def advisor_leave_view(request):
    leaves = LeaveReportAdvisor.objects.all()
    context = {
        "leaves": leaves
    }
    return render(request, 'hod_template/advisor_leave_view.html', context)


def advisor_leave_approve(request, leave_id):
    leave = LeaveReportAdvisor.objects.get(id=leave_id)
    leave.leave_status = 1
    leave.save()
    
    # Send email notification to advisor about leave approval
    try:
        from .utils import send_leave_status_update_email
        send_leave_status_update_email(leave.advisor_id, leave, 1)
    except Exception as e:
        print(f"Error sending leave approval email: {str(e)}")
    
    return redirect('advisor_leave_view')


def advisor_leave_reject(request, leave_id):
    leave = LeaveReportAdvisor.objects.get(id=leave_id)
    leave.leave_status = 2
    leave.save()
    
    # Send email notification to advisor about leave rejection
    try:
        from .utils import send_leave_status_update_email
        send_leave_status_update_email(leave.advisor_id, leave, 2)
    except Exception as e:
        print(f"Error sending leave rejection email: {str(e)}")
    
    return redirect('advisor_leave_view')


def technical_view_attendance(request):
    subjects = Subjects.objects.all()
    session_years = SessionYearModel.objects.all()
    context = {
        "subjects": subjects,
        "session_years": session_years
    }
    return render(request, "hod_template/technical_view_attendance.html", context)


@csrf_exempt
def technical_get_attendance_dates(request):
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
def technical_get_attendance_student(request):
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


def technical_profile(request):
    user = CustomUser.objects.get(id=request.user.id)

    context={
        "user": user
    }
    return render(request, 'hod_template/technical_profile.html', context)


def technical_profile_update(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method!")
        return redirect('technical_profile')
    else:
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password = request.POST.get('password')

        try:
            customuser = CustomUser.objects.get(id=request.user.id)
            customuser.first_name = first_name
            customuser.last_name = last_name
            if password != None and password != "":
                customuser.set_password(password)
            customuser.save()
            messages.success(request, "Profile Updated Successfully")
            return redirect('technical_profile')
        except:
            messages.error(request, "Failed to Update Profile")
            return redirect('technical_profile')
    


def advisor_profile(request):
    pass


def student_profile(requtest):
    return None


# Holiday Management Views
def manage_holidays(request):
    holidays = Holiday.objects.all().order_by('date')
    context = {
        "holidays": holidays
    }
    return render(request, "hod_template/manage_holidays.html", context)

def add_holiday(request):
    return render(request, "hod_template/add_holiday_template.html")

def add_holiday_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method")
        return redirect('add_holiday')
    else:
        name = request.POST.get('name')
        date = request.POST.get('date')
        end_date = request.POST.get('end_date')
        description = request.POST.get('description')
        is_active = request.POST.get('is_active') == 'on'
        
        try:
            holiday = Holiday(
                name=name,
                date=date,
                end_date=end_date if end_date else None,
                description=description,
                is_active=is_active
            )
            holiday.save()
            messages.success(request, "Holiday Added Successfully!")
            return redirect('manage_holidays')
        except Exception as e:
            messages.error(request, f"Failed to Add Holiday: {str(e)}")
            return redirect('add_holiday')

def edit_holiday(request, holiday_id):
    holiday = Holiday.objects.get(id=holiday_id)
    context = {
        "holiday": holiday,
    }
    return render(request, "hod_template/edit_holiday_template.html", context)

def edit_holiday_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method")
        return redirect('manage_holidays')
    else:
        holiday_id = request.POST.get('holiday_id')
        name = request.POST.get('name')
        date = request.POST.get('date')
        end_date = request.POST.get('end_date')
        description = request.POST.get('description')
        is_active = request.POST.get('is_active') == 'on'
        
        try:
            holiday = Holiday.objects.get(id=holiday_id)
            holiday.name = name
            holiday.date = date
            holiday.end_date = end_date if end_date else None
            holiday.description = description
            holiday.is_active = is_active
            holiday.save()
            
            messages.success(request, "Holiday Updated Successfully!")
            return redirect('manage_holidays')
        except Exception as e:
            messages.error(request, f"Failed to Update Holiday: {str(e)}")
            return redirect('edit_holiday', holiday_id=holiday_id)

def delete_holiday(request, holiday_id):
    try:
        holiday = Holiday.objects.get(id=holiday_id)
        holiday.delete()
        messages.success(request, "Holiday Deleted Successfully!")
        return redirect('manage_holidays')
    except Exception as e:
        messages.error(request, f"Failed to Delete Holiday: {str(e)}")
        return redirect('manage_holidays')


# Session Year Management Views
def manage_session_year(request):
    session_years = SessionYearModel.objects.all()
    context = {
        "session_years": session_years
    }
    return render(request, "hod_template/manage_session_year_template.html", context)


def add_session_year(request):
    return render(request, "hod_template/add_session_year_template.html")


@csrf_exempt
def add_session_year_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method")
        return redirect('add_session_year')
    else:
        session_start_year = request.POST.get('session_start_year')
        session_end_year = request.POST.get('session_end_year')

        try:
            session_year = SessionYearModel(session_start_year=session_start_year, session_end_year=session_end_year)
            session_year.save()
            messages.success(request, "Session Year Added Successfully!")
            return redirect('manage_session_year')
        except Exception as e:
            messages.error(request, f"Failed to Add Session Year: {str(e)}")
            return redirect('add_session_year')


def edit_session_year(request, session_year_id):
    session_year = SessionYearModel.objects.get(id=session_year_id)
    context = {
        "session_year": session_year,
        "id": session_year_id
    }
    return render(request, "hod_template/edit_session_year_template.html", context)


@csrf_exempt
def edit_session_year_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method")
        return redirect('manage_session_year')
    else:
        session_year_id = request.POST.get('session_year_id')
        session_start_year = request.POST.get('session_start_year')
        session_end_year = request.POST.get('session_end_year')

        try:
            session_year = SessionYearModel.objects.get(id=session_year_id)
            session_year.session_start_year = session_start_year
            session_year.session_end_year = session_end_year
            session_year.save()

            messages.success(request, "Session Year Updated Successfully!")
            return redirect('manage_session_year')
        except Exception as e:
            messages.error(request, f"Failed to Update Session Year: {str(e)}")
            return redirect('edit_session_year', session_year_id=session_year_id)


def delete_session_year(request, session_year_id):
    try:
        session_year = SessionYearModel.objects.get(id=session_year_id)
        session_year.delete()
        messages.success(request, "Session Year Deleted Successfully!")
        return redirect('manage_session_year')
    except Exception as e:
        messages.error(request, f"Failed to Delete Session Year: {str(e)}")
        return redirect('manage_session_year')
