from django.contrib import admin

from .models import Assignment, Course, Program, Submission, TeachingResource, TutoringAppointment, Unit


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ("title", "teacher")
    search_fields = ("title",)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "program", "teacher", "subject")
    search_fields = ("title", "subject")
    filter_horizontal = ("prerequisites",)


@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "order")
    list_filter = ("course",)
    search_fields = ("title",)


@admin.register(TeachingResource)
class TeachingResourceAdmin(admin.ModelAdmin):
    list_display = ("title", "unit", "url")
    search_fields = ("title",)


@admin.register(TutoringAppointment)
class TutoringAppointmentAdmin(admin.ModelAdmin):
    list_display = ("title", "scheduled_for", "tutor", "tutee", "course")
    search_fields = ("title",)


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "teacher")
    search_fields = ("title",)


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ("assignment", "student", "submitted_at")
    list_filter = ("assignment",)
