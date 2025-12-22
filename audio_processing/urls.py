from django.urls import path
from . import views

urlpatterns = [
    path('transcribe/', views.transcribe_view, name='transcribe'),
    path('respond/', views.response_view, name='respond'),
    path('speak/', views.tts_view, name='speak'),
    path('upload_and_analyze_mood/', views.upload_and_analyze_mood, name='upload_and_analyze_mood'),
]
