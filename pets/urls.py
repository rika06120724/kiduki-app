from django.urls import path
from .views import create_pet, my_page, edit_pet, show_settings, show_account

app_name = 'pets'
urlpatterns = [
    path('register/', create_pet, name='register'),
    path('my_page/', my_page, name='my_page'),
    path('edit/<int:pet_id>/', edit_pet, name='edit'),
    path('settings/', show_settings, name='settings'),
    path('account/', show_account, name='account'),
]
