from django.urls import path
from . import views

app_name = 'records'

urlpatterns = [
    path('create/<int:pet_id>/', views.create_record, name='create'),
    path('calendar/<int:pet_id>/<int:year>/<int:month>/', views.show_calendar, name='calendar'),
    path('result/<int:pet_id>/<int:year>/<int:month>/<int:day>/', views.show_result, name='result'),
        path('latest/<int:pet_id>/', views.show_latest_result, name='latest_result'),
]