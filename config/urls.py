from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from core import frontend_views
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('accounts.urls')),
    path('api/', include('core.urls')),
    path('api-auth/', include('rest_framework.urls')),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', frontend_views.register, name='register'),
    path('register/done/', frontend_views.register_done, name='register_done'),
    path('', frontend_views.dashboard, name='dashboard'),
    path('courses/', frontend_views.course_list, name='course_list'),
    path('programs/new/', frontend_views.create_program, name='create_program'),
    path('courses/new/', frontend_views.create_course, name='create_course'),
    path('courses/<uuid:course_pk>/units/new/', frontend_views.create_unit, name='create_unit'),
    path('units/<uuid:unit_pk>/resources/new/', frontend_views.create_teaching_resource, name='create_teaching_resource'),
    path('assignments/new/', frontend_views.create_assignment, name='create_assignment'),
    path('tutoring/request/', frontend_views.create_tutoring_appointment, name='create_tutoring_appointment'),
    path('tutoring/<uuid:pk>/cancel/', frontend_views.cancel_tutoring_appointment, name='cancel_tutoring_appointment'),
    path('courses/<uuid:pk>/', frontend_views.course_detail, name='course_detail'),
    path('assignments/<uuid:pk>/', frontend_views.assignment_detail, name='assignment_detail')
]
