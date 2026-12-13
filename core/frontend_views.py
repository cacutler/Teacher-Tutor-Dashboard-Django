from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .forms import AssignmentForm, CourseForm, ProgramForm, RegistrationForm, TeachingResourceForm, TutoringAppointmentForm, UnitForm
from .models import Assignment, Course, Program, Submission, TeachingResource, TutoringAppointment, Unit
def register(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("register_done")
    else:
        form = RegistrationForm()
    return render(request, "registration/register.html", {"form": form})
def register_done(request):
    return render(request, "registration/register_done.html")
@login_required
def dashboard(request):
    user = request.user
    programs = user.programs_taught.all()
    assignments = Assignment.objects.select_related("course", "course__program")
    if not user.is_superuser:
        assignments = assignments.filter(course__program__teacher=user)
    context = {
        "programs_taught": Program.objects.all() if user.is_superuser else programs,
        "assignments_created": assignments,
        "teacher_submissions": Submission.objects.select_related("assignment", "student").filter(assignment__course__program__teacher=user).order_by("-submitted_at") if not user.is_superuser else Submission.objects.select_related("assignment", "student").all().order_by("-submitted_at"),
        "my_submissions": user.submissions.select_related("assignment").all(),
        "tutoring_as_tutor": user.tutoring_as_tutor.select_related("tutee", "course").all(),
        "tutoring_as_tutee": user.tutoring_as_tutee.select_related("tutor", "course").all()
    }
    return render(request, "core/dashboard.html", context)
@login_required
def course_list(request):
    courses = Course.objects.select_related("program", "program__teacher").all()
    return render(request, "core/course_list.html", {"courses": courses})
@login_required
def course_detail(request, pk):
    course = get_object_or_404(Course.objects.select_related("program", "program__teacher").prefetch_related("assignments", "units__resources"), pk=pk)
    return render(request, "core/course_detail.html", {"course": course, "can_manage": request.user.is_superuser or course.teacher_id == request.user.id})


@login_required
def create_unit(request, course_pk):
    course = get_object_or_404(Course.objects.select_related("program"), pk=course_pk)
    if not (request.user.is_superuser or request.user.is_staff or course.teacher_id == request.user.id):
        return redirect("course_detail", pk=course.pk)
    form = UnitForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        unit = form.save(commit=False)
        unit.course = course
        unit.save()
        return redirect("course_detail", pk=course.pk)
    return render(request, "core/form_page.html", {"form": form, "heading": f"Add unit to {course.title}"})


@login_required
def create_teaching_resource(request, unit_pk):
    unit = get_object_or_404(Unit.objects.select_related("course", "course__program"), pk=unit_pk)
    if not (request.user.is_superuser or request.user.is_staff or unit.course.teacher_id == request.user.id):
        return redirect("course_detail", pk=unit.course_id)
    form = TeachingResourceForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        resource = form.save(commit=False)
        resource.unit = unit
        resource.save()
        return redirect("course_detail", pk=unit.course_id)
    return render(request, "core/form_page.html", {"form": form, "heading": f"Add resource to {unit.title}"})


@login_required
def create_program(request):
    if not request.user.is_superuser and not request.user.is_staff:
        return redirect("dashboard")
    form = ProgramForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        program = form.save(commit=False)
        program.teacher = request.user
        program.save()
        return redirect("course_list")
    return render(request, "core/form_page.html", {"form": form, "heading": "Create a program"})


@login_required
def create_course(request):
    if not request.user.is_superuser and not request.user.is_staff:
        return redirect("dashboard")
    form = CourseForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("course_list")
    return render(request, "core/form_page.html", {"form": form, "heading": "Create a class"})


@login_required
def create_assignment(request):
    if not request.user.is_superuser and not request.user.is_staff:
        return redirect("dashboard")
    initial = {"course": request.GET.get("course")} if request.method == "GET" and request.GET.get("course") else None
    form = AssignmentForm(request.POST or None, user=request.user, initial=initial)
    if request.method == "POST" and form.is_valid():
        assignment = form.save(commit=False)
        assignment.teacher = request.user
        assignment.save()
        return redirect("assignment_detail", pk=assignment.pk)
    return render(request, "core/form_page.html", {"form": form, "heading": "Create an assignment"})


@login_required
def create_tutoring_appointment(request):
    form = TutoringAppointmentForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        appointment = form.save(commit=False)
        appointment.tutee = request.user
        appointment.save()
        return redirect("dashboard")
    return render(request, "core/form_page.html", {"form": form, "heading": "Request tutoring"})


@login_required
def cancel_tutoring_appointment(request, pk):
    if request.method == "POST":
        appointment = get_object_or_404(TutoringAppointment, pk=pk)
        if request.user.is_superuser or request.user.pk in (appointment.tutor_id, appointment.tutee_id):
            appointment.delete()
    return redirect("dashboard")
@login_required
def assignment_detail(request, pk):
    assignment = get_object_or_404(Assignment.objects.select_related("course", "teacher"), pk=pk)
    is_teacher = request.user.is_superuser or request.user.is_staff or assignment.course.teacher_id == request.user.id
    my_submission = None
    if not is_teacher:
        my_submission = Submission.objects.filter(assignment=assignment, student=request.user).first()
    if request.method == "POST" and not is_teacher:
        entry = request.FILES.get("entry")
        if entry:
            submission, _ = Submission.objects.update_or_create(assignment=assignment, student=request.user, defaults={"entry": entry})
            return redirect("assignment_detail", pk=pk)
    context = {
        "assignment": assignment,
        "is_teacher": is_teacher,
        "my_submission": my_submission,
        "submissions": (assignment.submissions.select_related("student").all() if is_teacher else None)
    }
    return render(request, "core/assignment_detail.html", context)
