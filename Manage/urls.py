"""
URL configuration for Manage project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from app import views
from django.conf import settings
from django.conf.urls.static import static
urlpatterns = [
    path('admin/', admin.site.urls),
    path("signup/",views.UserRegistrationView.as_view(), name='signup'),
    path("login/", views.CommonLoginView.as_view(), name='login'),
    path("batch/create/", views.BatchCreateView.as_view(), name='batch_create'),
    path('batch/update/<int:batch_id>/',views.BatchUpdateView.as_view(), name='batch_update'),
    path("logout/", views.LogoutView.as_view(), name='logout'),
    path("student/dashboard/", views.StudentDashboardView.as_view(), name='student_dashboard'),
    path("faculty/dashboard/", views.FacultyDashboardView.as_view(), name='faculty_dashboard'),
    path('dashboard/admin/', views.AdminDashboardView.as_view(), name='admin_dashboard'),\
    path('tasks/<int:task_id>/submit/', views.SubmitTaskView.as_view(), name='submit_task'),
    path('batch/<int:batch_id>/tasks/', views.BatchTaskView.as_view(), name='batch_task_view'),
    path('tasks/<int:task_id>/',views.TaskDetailView.as_view(), name='task_detail'),
   
    
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
