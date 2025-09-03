from django.shortcuts import render, redirect, get_object_or_404
from app.forms import CustomUserCreationForm,BatchForm,SubmissionForm
from app.models import User, Batch, Task, Submission
from django.views import View
from django.contrib.auth import login, authenticate, logout
from django.utils.dateparse import parse_date
from django.utils.decorators import method_decorator
from app.decorators import role_required


class UserRegistrationView(View):

    template_name='register.html'

    form_class=CustomUserCreationForm

    def get(self, request, *args, **kwargs):

        form_instance=self.form_class()

        return render(request, self.template_name, {'form': form_instance})
    
    def post(self, request, *args, **kwargs):

        form_data=request.POST

        form_instance=self.form_class(form_data)

        if form_instance.is_valid():

            user=form_instance.save()

            username=form_instance.cleaned_data.get('username')

            password=form_instance.cleaned_data.get('password1')

            user=authenticate(username=username, password=password)

            if user is not None:

                login(request, user)

                return redirect('login')
            
        return render(request, self.template_name, {'form': form_instance})

class CommonLoginView(View):

    template_name = 'common_login.html'

    def get(self, request):

        return render(request, self.template_name)

    def post(self, request):

        username = request.POST.get('username')

        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:

            login(request, user)

            if user.role == 'student':
                return redirect('student_dashboard')
            elif user.role == 'faculty':
                return redirect('faculty_dashboard')
            elif user.role == 'admin':
                return redirect('admin_dashboard')

        return render(request, self.template_name)

@method_decorator(role_required('admin'), name='dispatch')
class BatchCreateView(View):

    template_name = 'batch_create.html'

    form_class = BatchForm

    def get(self, request, *args, **kwargs):

        form_instance = self.form_class()

        return render(request, self.template_name, {'form': form_instance})

    def post(self, request, *args, **kwargs):

        form_instance = self.form_class(request.POST)

        if form_instance.is_valid():

            batch = form_instance.save(commit=False)

            batch.created_by = request.user  

            batch.save()

            form_instance.save_m2m() 

            return redirect('admin_dashboard')  

        return render(request, self.template_name, {'form': form_instance})

@method_decorator(role_required('admin'), name='dispatch')
class BatchUpdateView(View):

    template_name = 'batch_update.html'  
    
    form_class = BatchForm

    def get(self, request, *args, **kwargs):

        batch_id = kwargs.get('batch_id')

        batch = get_object_or_404(Batch, id=batch_id)

        form_instance = self.form_class(instance=batch)

        return render(request, self.template_name, {'form': form_instance, 'batch': batch})

    def post(self, request, *args, **kwargs):

        batch_id = kwargs.get('batch_id')

        batch = get_object_or_404(Batch, id=batch_id)

        form_instance = self.form_class(request.POST, instance=batch)

        if form_instance.is_valid():

            form_instance.save()

            return redirect('admin_dashboard') 

        return render(request, self.template_name, {'form': form_instance, 'batch': batch})

class LogoutView(View):

    def get(self, request, *args, **kwargs):

        logout(request)

        return redirect('login')

class StudentDashboardView(View):

    template_name = "student_dashboard.html"

    def get(self, request, *args, **kwargs):

        if not request.user.is_authenticated or request.user.role != 'student':

            return redirect('login')

        user = request.user

        student_batches = Batch.objects.filter(students=user)

        batch_id = request.GET.get('batch_id', '')

        due_date_str = request.GET.get('due_date', '')

        tasks = Task.objects.filter(batch__in=student_batches)

        if batch_id and student_batches.filter(id=batch_id).exists():

            tasks = tasks.filter(batch_id=batch_id)

        elif batch_id:

            tasks = Task.objects.none()

        if due_date_str:

            due_date = parse_date(due_date_str)

            if due_date:

                tasks = tasks.filter(due_date__lte=due_date)

        submissions = Submission.objects.filter(student=user, task__in=tasks)

        submitted_task_ids = submissions.values_list('task_id', flat=True)

        submissions_dict = {sub.task_id: sub for sub in submissions}

        for task in tasks:

            task.submission = submissions_dict.get(task.id)

        submitted_task_count = tasks.filter(id__in=submitted_task_ids).count()

        not_submitted_task_count = tasks.exclude(id__in=submitted_task_ids).count()

        context = {
            'batches': student_batches,
            'tasks': tasks,
            'submitted_task_ids': submitted_task_ids,
            'selected_batch_id': batch_id,
            'selected_due_date': due_date_str,
            'submitted_task_count': submitted_task_count,
            'not_submitted_task_count': not_submitted_task_count,
        }

        return render(request, self.template_name, context)

    def post(self, request, *args, **kwargs):

        if not request.user.is_authenticated or request.user.role != 'student':

            return redirect('login')

        return redirect('student_dashboard')

class FacultyDashboardView(View):

    template_name = 'faculty_dashboard.html'

    def is_faculty(self, user):

        return user.is_authenticated and getattr(user, 'role', None) == 'faculty'

    def get(self, request, *args, **kwargs):

        user = request.user

        if not self.is_faculty(user):

            return redirect('login')

       
        tasks = Task.objects.filter(created_by=user)

        batches = Batch.objects.filter(faculty=user)

        return render(request, self.template_name, {'tasks': tasks,'batches': batches, })

    def post(self, request, *args, **kwargs):

        user = request.user

        if not self.is_faculty(user):

            return redirect('login')

        
        batches = Batch.objects.filter(faculty=user)

       
        task_title = request.POST.get('title')

        task_description = request.POST.get('description')

        batch_id = request.POST.get('batch_id')

        due_date = request.POST.get('due_date')  

        
        try:
            batch = batches.get(id=batch_id)
        except Batch.DoesNotExist:
            return redirect('faculty_dashboard') 

      
        Task.objects.create(
            title=task_title,
            description=task_description,
            batch=batch,
            created_by=user,
            due_date=due_date
        )

    
        tasks = Task.objects.filter(created_by=user)

        return render(request, self.template_name, {'tasks': tasks,'batches': batches,'success': 'Task created successfully.',})

class AdminDashboardView(View):

    template_name = 'admin_dashboard.html'

    def is_admin(self, user):

        return user.is_authenticated and getattr(user, 'role', None) == 'admin'

    def get_batches(self, user):

       
        return Batch.objects.filter(created_by=user)

    def get_context_data(self, user):
        
        return {
            'batches': self.get_batches(user),
            'tasks': Task.objects.all().order_by('-created_at')[:10],
            'submissions': Submission.objects.all().order_by('-submitted_at')[:10],
        }

    def get(self, request, *args, **kwargs):

        user = request.user

        if not self.is_admin(user):

            return redirect('login')

        context = self.get_context_data(user)

        return render(request, self.template_name, context)

    def post(self, request, *args, **kwargs):

        user = request.user

        if not self.is_admin(user):
            
            return redirect('login')

        context = self.get_context_data(user)

        return render(request, self.template_name, context)

@method_decorator(role_required('student'), name='dispatch')
class SubmitTaskView(View):

    template_name = 'submit_task.html'

    form_class = SubmissionForm

    def get(self, request, task_id, *args, **kwargs):

        task = get_object_or_404(Task, id=task_id)

        form = self.form_class()

        return render(request, self.template_name, {'form': form,'task': task})

    def post(self, request, task_id, *args, **kwargs):

        task = get_object_or_404(Task, id=task_id)

        form = self.form_class(request.POST, request.FILES)
        
        if form.is_valid():

            submission = form.save(commit=False)

            submission.task = task

            submission.student = request.user

            submission.save()

            return redirect('student_dashboard')  

        return render(request, self.template_name, {'form': form,'task': task})

@method_decorator(role_required('faculty'), name='dispatch')
class BatchTaskView(View):

    template_name = 'batch_task.html'

    def get(self, request, batch_id, *args, **kwargs):

        batch = get_object_or_404(Batch, id=batch_id)

        tasks = Task.objects.filter(batch=batch)

        return render(request, self.template_name, {'batch': batch, 'tasks': tasks})

    def post(self, request, batch_id, *args, **kwargs):

        batch = get_object_or_404(Batch, id=batch_id)

        tasks = Task.objects.filter(batch=batch)

        return render(request, self.template_name, {'batch': batch, 'tasks': tasks})

@method_decorator(role_required('faculty'), name='dispatch')    
class TaskDetailView(View):

    template_name = 'task_detail.html'

    def get(self, request, task_id, *args, **kwargs):

        task = get_object_or_404(Task, id=task_id)

       
        all_students = task.batch.students.all()

        submissions = Submission.objects.filter(task=task).order_by('-submitted_at')

        submitted_student_ids = submissions.values_list('student_id', flat=True)

        submitted_students = all_students.filter(id__in=submitted_student_ids)

        not_submitted_students = all_students.exclude(id__in=submitted_student_ids)

        context = {
            'task': task,
            'submissions': submissions,
            'submitted_students': submitted_students,
            'not_submitted_students': not_submitted_students,
            'total_students': all_students.count(),
        }

        return render(request, self.template_name, context)

    def post(self, request, task_id, *args, **kwargs):

        task = get_object_or_404(Task, id=task_id)

        
        if request.user.role == 'student' and task.batch not in request.user.student_batches.all():

            return redirect('faculty_dashboard')

        submission_id = request.POST.get('submission_id')

        action = request.POST.get('action')

        if submission_id and action in ['approve', 'reject']:

            submission = Submission.objects.filter(id=submission_id, task=task).first()

            if submission:

                submission.status = 'approved' if action == 'approve' else 'rejected'
                
                submission.save()

        return redirect('task_detail', task_id=task.id)


