from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied
from .models import Assignment, Course, Program, Submission, TeachingResource, TutoringAppointment, Unit
from .serializers import AssignmentSerializer, CourseSerializer, ProgramSerializer, SubmissionSerializer, TeachingResourceSerializer, TutoringAppointmentSerializer, UnitSerializer
class IsTeacherOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.user.is_staff:
            return True
        return obj.teacher == request.user
class ProgramViewSet(viewsets.ModelViewSet):
    queryset = Program.objects.select_related("teacher").order_by("title")
    serializer_class = ProgramSerializer
    permission_classes = [permissions.IsAuthenticated, IsTeacherOrReadOnly]
    def perform_create(self, serializer):
        serializer.save(teacher=self.request.user)
class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.select_related("program", "program__teacher").order_by("title")
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticated, IsTeacherOrReadOnly]
    def perform_create(self, serializer):
        program = serializer.validated_data["program"]
        if not self.request.user.is_staff and program.teacher_id != self.request.user.id:
            raise PermissionDenied("You don't teach this program.")
        serializer.save()
class UnitViewSet(viewsets.ModelViewSet):
    queryset = Unit.objects.select_related("course", "course__program").order_by("course__title", "order")
    serializer_class = UnitSerializer
    permission_classes = [permissions.IsAuthenticated, IsTeacherOrReadOnly]
    def perform_create(self, serializer):
        course = serializer.validated_data["course"]
        if not self.request.user.is_staff and course.teacher_id != self.request.user.id:
            raise PermissionDenied("You don't teach this course.")
        serializer.save()
class TeachingResourceViewSet(viewsets.ModelViewSet):
    queryset = TeachingResource.objects.select_related("unit", "unit__course", "unit__course__program").order_by("title")
    serializer_class = TeachingResourceSerializer
    permission_classes = [permissions.IsAuthenticated, IsTeacherOrReadOnly]
    def perform_create(self, serializer):
        unit = serializer.validated_data["unit"]
        if not self.request.user.is_staff and unit.course.teacher_id != self.request.user.id:
            raise PermissionDenied("You don't teach this course.")
        serializer.save()
class AssignmentViewSet(viewsets.ModelViewSet):
    queryset = Assignment.objects.select_related("teacher", "course").order_by("title")
    serializer_class = AssignmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsTeacherOrReadOnly]
    def perform_create(self, serializer):
        serializer.save(teacher=self.request.user)
class SubmissionViewSet(viewsets.ModelViewSet):
    serializer_class = SubmissionSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        user = self.request.user
        qs = Submission.objects.select_related("assignment", "student").order_by("-submitted_at")
        if user.is_staff:
            return qs
        return qs.filter(student=user) | qs.filter(assignment__teacher=user)
    def perform_create(self, serializer):
        serializer.save(student=self.request.user)
class TutoringAppointmentViewSet(viewsets.ModelViewSet):
    serializer_class = TutoringAppointmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        user = self.request.user
        qs = TutoringAppointment.objects.select_related("tutor", "tutee", "course").order_by("title")
        if user.is_staff:
            return qs
        return qs.filter(tutor=user) | qs.filter(tutee=user)
    def perform_create(self, serializer):
        serializer.save(tutee=self.request.user)
