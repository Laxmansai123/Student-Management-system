# from channels.auth import login, logout
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponseRedirect, HttpResponse
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_exempt
from django.utils.decorators import method_decorator
from django.contrib.auth.backends import ModelBackend
from django.conf import settings
from django.utils import timezone
from django.urls import reverse
import datetime
import logging

from student_management_app.EmailBackEnd import EmailBackEnd
from student_management_app.models import CustomUser, OTPVerification, Students
from student_management_app.utils import generate_otp, send_otp_email


def clear_sessions():
    # Clear all sessions to fix corrupted session data
    Session.objects.all().delete()


def home(request):
    # First clear any corrupted sessions
    try:
        # Check if the session is corrupted
        request.session.test_cookie_worked()
    except:
        # If we get an error, clear the session
        if hasattr(request, 'session'):
            request.session.flush()
        # Also clear the cookies
        response = render(request, 'index.html')
        response.delete_cookie('sessionid')
        return response
    
    return render(request, 'index.html')


@ensure_csrf_cookie
def loginPage(request):
    if request.user.is_authenticated:
        if request.user.user_type == '1':
            return redirect('technical_home')
        elif request.user.user_type == '2':
            return redirect('advisor_home')
        else:
            return redirect('student_home')
    return render(request, 'login.html')


@csrf_exempt
def doLogin(request):
    if request.method != "POST":
        return HttpResponse("<h2>Method Not Allowed</h2>")
    else:
        # Get the authentication backend
        email = request.POST.get('email')
        password = request.POST.get('password')
        user_type = request.POST.get('user_type', '')
        
        # Use Django's authenticate function instead of calling the backend directly
        user = authenticate(request, username=email, password=password)
        
        # Check if user exists and matches the selected user type
        if user is not None:
            # If a specific user type was selected, verify that the user matches that type
            if user_type and user.user_type != user_type:
                if user_type == '1':
                    messages.error(request, "This account is not a Technical account!")
                elif user_type == '2':
                    messages.error(request, "This account is not an Advisor account!")
                elif user_type == '3':
                    messages.error(request, "This account is not a Student account!")
                else:
                    messages.error(request, "Invalid user type selected!")
                return redirect('login')
            
            # Check if user is a student who needs OTP verification
            if user.user_type == '3':  # Student
                # Generate and save OTP
                otp = generate_otp()
                
                # Delete any existing OTP records for this user
                OTPVerification.objects.filter(user=user).delete()
                
                # Create new OTP record
                otp_record = OTPVerification(
                    user=user,
                    otp=otp,
                    is_verified=False
                )
                otp_record.save()
                
                # Send OTP by email
                try:
                    success, error_message = send_otp_email(user, otp)
                    
                    # Pass user ID to OTP verification page
                    context = {
                        'user_id': user.id,
                        'expiry_time': settings.OTP_EXPIRY_TIME
                    }
                    
                    if not success:
                        messages.error(request, error_message)
                        # Still allow testing with the generated OTP
                        context['show_test_otp'] = True
                        context['test_otp'] = otp
                        context['email_failed'] = True
                    
                    return render(request, 'otp_verification.html', context)
                except Exception as e:
                    messages.error(request, f"Error in OTP process: {str(e)}")
                    return redirect('login')
            
            # For non-student users, proceed with login
            login(request, user)
            user_type = user.user_type
            
            if user_type == '1':
                return redirect('technical_home')
                
            elif user_type == '2':
                return redirect('advisor_home')
            
            else:
                messages.error(request, "Invalid Login!")
                return redirect('login')
        else:
            messages.error(request, "Invalid Login Credentials!")
            return redirect('login')


@ensure_csrf_cookie
def verify_otp(request):
    if request.method != "POST":
        return redirect('login')
    
    user_id = request.POST.get('user_id')
    otp_entered = request.POST.get('otp')
    
    if not user_id or not otp_entered:
        messages.error(request, "Invalid request. Please try logging in again.")
        return redirect('login')
    
    try:
        user = CustomUser.objects.get(id=user_id)
        
        # Check if user is a student
        if user.user_type != '3':
            messages.error(request, "Only students need OTP verification.")
            return redirect('login')
        
        # Get the latest OTP record
        otp_record = OTPVerification.objects.filter(user=user).order_by('-created_at').first()
        
        if not otp_record:
            messages.error(request, "OTP verification failed. Please try logging in again.")
            return redirect('login')
        
        # Check if OTP is expired
        if otp_record.is_expired():
            messages.error(request, "OTP has expired. Please request a new OTP.")
            return redirect('login')
        
        # Check if OTP matches
        if otp_record.otp != otp_entered:
            messages.error(request, "Invalid OTP. Please try again.")
            context = {
                'user_id': user.id,
                'expiry_time': settings.OTP_EXPIRY_TIME
            }
            return render(request, 'otp_verification.html', context)
    
        
        # Mark OTP as verified
        otp_record.is_verified = True
        otp_record.save()
        
        # Ensure user is logged out first to clear any existing session
        logout(request)
        
        # Log the user in
        login(request, user)
        
        # Verify the student exists
        student = Students.objects.get(technical=user)
        
        # Direct redirect to student home
        response = HttpResponseRedirect('/student_home/')
        
        # Set a success message
        messages.success(request, "Login successful! Welcome to the Student Portal.")
        
        return response
            
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found. Please try logging in again.")
    except Students.DoesNotExist:
        messages.error(request, "Student profile not found. Please contact technical administrator.")
        logout(request)  # Logout since student profile doesn't exist
    except Exception as e:
        messages.error(request, f"An error occurred: {str(e)}")
    
    return redirect('login')


@ensure_csrf_cookie
def resend_otp(request):
    user_id = request.GET.get('user_id')
    
    if not user_id:
        messages.error(request, "Invalid request.")
        return redirect('login')
    
    try:
        user = CustomUser.objects.get(id=user_id)
        
        # Generate new OTP
        otp = generate_otp()
        
        # Delete any existing OTP records for this user
        OTPVerification.objects.filter(user=user).delete()
        
        # Create new OTP record
        otp_record = OTPVerification(
            user=user,
            otp=otp,
            is_verified=False
        )
        otp_record.save()
        
        # Send OTP by email
        send_otp_email(user, otp)
        
        messages.success(request, "A new OTP has been sent to your email.")
        context = {
            'user_id': user.id,
            'expiry_time': settings.OTP_EXPIRY_TIME
        }
        return render(request, 'otp_verification.html', context)
        
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found. Please try logging in again.")
        return redirect('login')
    except Exception as e:
        messages.error(request, f"Failed to resend OTP: {str(e)}")
        return redirect('login')


def get_user_details(request):
    if request.user != None:
        return HttpResponse("User: "+request.user.email+" User Type: "+request.user.user_type)
    else:
        return HttpResponse("Please Login First")


def logout_user(request):
    logout(request)
    return HttpResponseRedirect('/')
