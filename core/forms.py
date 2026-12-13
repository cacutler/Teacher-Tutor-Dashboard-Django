from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q

from .models import Assignment, Course, Program, TeachingResource, TutoringAppointment, Unit

User = get_user_model()


class RegistrationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "first_name", "middle_name", "last_name", "birthdate", "gender")
        widgets = {"birthdate": forms.DateInput(attrs={"type": "date"})}


class ProgramForm(forms.ModelForm):
    class Meta:
        model = Program
        fields = ("title", "description")


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ("program", "title", "subject", "description")

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        qs = Program.objects.select_related("teacher")
        if not user.is_superuser:
            qs = qs.filter(teacher=user)
        self.fields["program"].queryset = qs.order_by("title")


class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ("course", "title", "description")

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        qs = Course.objects.select_related("program")
        if not user.is_superuser:
            qs = qs.filter(program__teacher=user)
        self.fields["course"].queryset = qs.order_by("title")


class UnitForm(forms.ModelForm):
    class Meta:
        model = Unit
        fields = ("title", "description", "order")


class TeachingResourceForm(forms.ModelForm):
    class Meta:
        model = TeachingResource
        fields = ("title", "description", "url")


class TutoringAppointmentForm(forms.ModelForm):
    scheduled_for = forms.DateTimeField(
        required=True,
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local"}),
    )

    class Meta:
        model = TutoringAppointment
        fields = ("tutor", "course", "title", "scheduled_for", "notes")

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["tutor"].queryset = User.objects.filter(
            Q(is_staff=True) | Q(programs_taught__isnull=False), is_active=True
        ).exclude(pk=user.pk).distinct().order_by("first_name", "username")
        self.fields["course"].queryset = Course.objects.select_related("program").order_by("title")
