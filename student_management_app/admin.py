from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, TechnicalHOD, Advisors, Courses, Subjects, Students, Attendance, AttendanceReport, LeaveReportStudent, LeaveReportAdvisor, FeedBackStudent, FeedBackAdvisors, NotificationStudent, NotificationAdvisors

# Register your models here.
class UserModel(UserAdmin):
    pass


admin.site.register(CustomUser, UserModel)

admin.site.register(TechnicalHOD)
admin.site.register(Advisors)
admin.site.register(Courses)
admin.site.register(Subjects)
admin.site.register(Students)
admin.site.register(Attendance)
admin.site.register(AttendanceReport)
admin.site.register(LeaveReportStudent)
admin.site.register(LeaveReportAdvisor)
admin.site.register(FeedBackStudent)
admin.site.register(FeedBackAdvisors)
admin.site.register(NotificationStudent)
admin.site.register(NotificationAdvisors)
