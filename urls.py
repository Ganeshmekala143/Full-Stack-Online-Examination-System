from django.urls import path
import views

urlpatterns = [
    # Students
    path('students/add/', views.add_student, name='add_student'),
    path('students/', views.get_students, name='get_students'),
    path('students/update/<str:id>/', views.update_student, name='update_student'),
    path('students/delete/<str:id>/', views.delete_student, name='delete_student'),

    # Exams
    path('exams/add/', views.add_exam, name='add_exam'),
    path('exams/', views.get_exams, name='get_exams'),
    path('exams/update/<str:id>/', views.update_exam, name='update_exam'),
    path('exams/delete/<str:id>/', views.delete_exam, name='delete_exam'),

    # Questions
    path('questions/add/', views.add_question, name='add_question'),
    path('questions/', views.get_questions, name='get_questions'),
    path('questions/update/<str:id>/', views.update_question, name='update_question'),
    path('questions/delete/<str:id>/', views.delete_question, name='delete_question'),

    # Submissions
    path('submissions/add/', views.add_submission, name='add_submission'),
    path('submissions/', views.get_submissions, name='get_submissions'),
    path('submissions/update/<str:id>/', views.update_submission, name='update_submission'),
    path('submissions/delete/<str:id>/', views.delete_submission, name='delete_submission'),

    # Results
    path('results/add/', views.add_result, name='add_result'),
    path('results/', views.get_results, name='get_results'),
    path('results/update/<str:id>/', views.update_result, name='update_result'),
    path('results/delete/<str:id>/', views.delete_result, name='delete_result'),
]
