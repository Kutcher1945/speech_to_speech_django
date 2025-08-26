from django.urls import path
from . import views

urlpatterns = [
    path('record/', views.record_view, name='record'),
    path('transcribe/', views.transcribe_view, name='transcribe'),
    path('respond/', views.response_view, name='respond'),
    path('speak/', views.tts_view, name='speak'),\
    path('record_and_respond/', views.record_and_respond_view, name='record_and_respond'),
    path('analyze_mood/', views.analyze_mood_view, name='analyze_mood'),
    path('upload_and_analyze_mood/', views.upload_and_analyze_mood, name='upload_and_analyze_mood'),
]
