from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver



class SessionYearModel(models.Model):
    id = models.AutoField(primary_key=True)
    session_start_year = models.DateField()
    session_end_year = models.DateField()
    objects = models.Manager()



# Overriding the Default Django Auth User and adding One More Field (user_type)
class CustomUser(AbstractUser):
    user_type_data = ((1, "HOD"), (2, "Advisor"), (3, "Student"))
    user_type = models.CharField(default=1, choices=user_type_data, max_length=10)



class TechnicalHOD(models.Model):
    id = models.AutoField(primary_key=True)
    technical = models.OneToOneField(CustomUser, on_delete = models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class Courses(models.Model):
    id = models.AutoField(primary_key=True)
    course_name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()

    # def __str__(self):
	#     return self.course_name


class Advisors(models.Model):
    id = models.AutoField(primary_key=True)
    technical = models.OneToOneField(CustomUser, on_delete = models.CASCADE)
    address = models.TextField()
    department = models.ForeignKey('Courses', on_delete=models.DO_NOTHING, null=True, blank=True, related_name="advisor_department")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()



class Subjects(models.Model):
    id =models.AutoField(primary_key=True)
    subject_name = models.CharField(max_length=255)
    course_id = models.ForeignKey(Courses, on_delete=models.CASCADE, default=1) #need to give defauult course
    advisor_id = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()



class Students(models.Model):
    id = models.AutoField(primary_key=True)
    technical = models.OneToOneField(CustomUser, on_delete = models.CASCADE)
    gender = models.CharField(max_length=50)
    profile_pic = models.FileField()
    address = models.TextField()
    course_id = models.ForeignKey(Courses, on_delete=models.DO_NOTHING, default=1)
    session_year_id = models.ForeignKey(SessionYearModel, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class Attendance(models.Model):
    # Subject Attendance
    id = models.AutoField(primary_key=True)
    subject_id = models.ForeignKey(Subjects, on_delete=models.DO_NOTHING)
    attendance_date = models.DateField()
    session_year_id = models.ForeignKey(SessionYearModel, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class AttendanceReport(models.Model):
    # Individual Student Attendance
    id = models.AutoField(primary_key=True)
    student_id = models.ForeignKey(Students, on_delete=models.DO_NOTHING)
    attendance_id = models.ForeignKey(Attendance, on_delete=models.CASCADE)
    status = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class LeaveReportStudent(models.Model):
    id = models.AutoField(primary_key=True)
    student_id = models.ForeignKey(Students, on_delete=models.CASCADE)
    
    # Leave types
    LEAVE_TYPE_CHOICES = (
        ('CL', 'Casual Leave'),
        ('OD', 'On-Duty Leave'),
        ('ML', 'Medical Leave'),
        ('EL', 'Emergency Leave')
    )
    leave_type = models.CharField(max_length=2, choices=LEAVE_TYPE_CHOICES, default='CL')
    
    # For On-Duty Leave categories
    OD_CATEGORY_CHOICES = (
        ('S', 'Short-Term (1 Day to 1 Week)'),
        ('L', 'Long-Term (More than 1 Week)')
    )
    od_category = models.CharField(max_length=1, choices=OD_CATEGORY_CHOICES, null=True, blank=True)
    
    # Date fields for leave period
    leave_date = models.CharField(max_length=255)  # Keeping existing field for backward compatibility
    leave_start_date = models.DateField(null=True, blank=True)
    leave_end_date = models.DateField(null=True, blank=True)
    leave_start_time = models.TimeField(null=True, blank=True)
    leave_end_time = models.TimeField(null=True, blank=True)
    
    # For Medical Leave documents
    medical_certificate = models.FileField(upload_to='medical_certificates/', null=True, blank=True)
    
    leave_message = models.TextField()
    
    leave_status = models.IntegerField(default=0)
    medical_certificate = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class LeaveReportAdvisor(models.Model):
    id = models.AutoField(primary_key=True)
    advisor_id = models.ForeignKey(Advisors, on_delete=models.CASCADE)
    leave_date = models.CharField(max_length=255)
    leave_start_date = models.DateField(null=True, blank=True)
    leave_end_date = models.DateField(null=True, blank=True)
    leave_start_time = models.TimeField(null=True, blank=True)
    leave_end_time = models.TimeField(null=True, blank=True)
    leave_message = models.TextField()
    leave_status = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class FeedBackStudent(models.Model):
    id = models.AutoField(primary_key=True)
    student_id = models.ForeignKey(Students, on_delete=models.CASCADE)
    feedback = models.TextField()
    feedback_reply = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class FeedBackAdvisors(models.Model):
    id = models.AutoField(primary_key=True)
    advisor_id = models.ForeignKey(Advisors, on_delete=models.CASCADE)
    feedback = models.TextField()
    feedback_reply = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()



class NotificationStudent(models.Model):
    id = models.AutoField(primary_key=True)
    student_id = models.ForeignKey(Students, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class NotificationAdvisors(models.Model):
    id = models.AutoField(primary_key=True)
    advisorf_id = models.ForeignKey(Advisors, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class StudentResult(models.Model):
    id = models.AutoField(primary_key=True)
    student_id = models.ForeignKey(Students, on_delete=models.CASCADE)
    subject_id = models.ForeignKey(Subjects, on_delete=models.CASCADE)
    subject_exam_marks = models.FloatField(default=0)
    subject_assignment_marks = models.FloatField(default=0)
    subject_exam_total_marks = models.FloatField(default=100)
    subject_assignment_total_marks = models.FloatField(default=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()
    
    def exam_percentage(self):
        if self.subject_exam_total_marks > 0:
            return round((self.subject_exam_marks / self.subject_exam_total_marks) * 100, 2)
        return 0
    
    def assignment_percentage(self):
        if self.subject_assignment_total_marks > 0:
            return round((self.subject_assignment_marks / self.subject_assignment_total_marks) * 100, 2)
        return 0


class Holiday(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()
    
    def __str__(self):
        if self.end_date and self.date != self.end_date:
            return f"{self.name} - {self.date} to {self.end_date}"
        else:
            return f"{self.name} - {self.date}"
    
    def duration_days(self):
        if self.end_date:
            return (self.end_date - self.date).days + 1
        return 1
    
    class Meta:
        ordering = ['date']


class OTPVerification(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    otp = models.CharField(max_length=6)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        """Check if OTP is expired based on settings.OTP_EXPIRY_TIME (in minutes)"""
        from django.utils import timezone
        from django.conf import settings
        
        expiry_time = self.created_at + timezone.timedelta(minutes=settings.OTP_EXPIRY_TIME)
        return timezone.now() > expiry_time
    objects = models.Manager()


#Creating Django Signals

# It's like trigger in database. It will run only when Data is Added in CustomUser model

@receiver(post_save, sender=CustomUser)
# Now Creating a Function which will automatically insert data in HOD, Advisor or Student
def create_user_profile(sender, instance, created, **kwargs):
    # if Created is true (Means Data Inserted)
    if created:
        # Check the user_type and insert the data in respective tables
        if instance.user_type == 1:
            TechnicalHOD.objects.create(technical=instance)
        if instance.user_type == 2:
            Advisors.objects.create(technical=instance)
        if instance.user_type == 3:
            # Get the first available course and session year
            try:
                course = Courses.objects.get(id=1)
            except Courses.DoesNotExist:
                # Create a default course if none exists
                course = Courses.objects.create(course_name="Default Course")
                
            try:
                session_year = SessionYearModel.objects.first()
                if not session_year:
                    # Create a default session if none exists
                    from datetime import date
                    session_year = SessionYearModel.objects.create(
                        session_start_year=date.today(),
                        session_end_year=date(date.today().year + 1, date.today().month, date.today().day)
                    )
            except Exception as e:
                print(f"Error creating default session year: {e}")
                
            Students.objects.create(
                technical=instance, 
                course_id=course,
                session_year_id=session_year,
                address="", 
                profile_pic="", 
                gender=""
            )
    

@receiver(post_save, sender=CustomUser)
def save_user_profile(sender, instance, **kwargs):
    if instance.user_type == 1:
        instance.technicalhod.save()
    if instance.user_type == 2:
        instance.advisors.save()
    if instance.user_type == 3:
        instance.students.save()
    
