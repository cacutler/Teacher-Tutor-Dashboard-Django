from rest_framework.routers import DefaultRouter
from .views import AssignmentViewSet, CourseViewSet, ProgramViewSet, SubmissionViewSet, TeachingResourceViewSet, TutoringAppointmentViewSet, UnitViewSet
router = DefaultRouter()
router.register("programs", ProgramViewSet, basename="program")
router.register("courses", CourseViewSet, basename="course")
router.register("units", UnitViewSet, basename="unit")
router.register("teaching-resources", TeachingResourceViewSet, basename="teachingresource")
router.register("assignments", AssignmentViewSet, basename="assignment")
router.register("submissions", SubmissionViewSet, basename="submission")
router.register("tutoring-appointments", TutoringAppointmentViewSet, basename="tutoringappointment")
urlpatterns = router.urls
