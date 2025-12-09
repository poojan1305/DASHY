from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('api/data/', views.api_data, name='api_data'),
    path('api/code-push-status/', views.code_push_status_api, name='code_push_status_api'),
    path('documents-chatbot/', views.documents_chatbot, name='documents_chatbot'),
    path('api/chatbot/', views.chatbot_api, name='chatbot_api'),
    path('api/documents/', views.documents_api, name='documents_api'),
    path('architecture/', views.architecture, name='architecture'),
    path('api/architecture/summary/', views.architecture_summary_api, name='architecture_summary_api'),
    path('monthly-run/', views.monthly_run, name='monthly_run'),
    path('api/monthly-run/', views.monthly_run_api, name='monthly_run_api'),
    path('api/sources-status/', views.sources_status_api, name='sources_status_api'),
    path('api/ukba-jobstreams/', views.ukba_jobstreams_api, name='ukba_jobstreams_api'),
    path('analysis/', views.analysis, name='analysis'),
    path('api/analysis/', views.analysis_api, name='analysis_api'),
    path('daily-run/', views.daily_run, name='daily_run'),
    path('api/daily-run/', views.daily_run_api, name='daily_run_api'),
]
