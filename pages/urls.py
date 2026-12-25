from django.urls import path
from .views import IndexView, HowToView, TermsView, PrivacyView

app_name = 'pages'

urlpatterns = [
    path('', IndexView.as_view(), name='index'),
    path('how-to/', HowToView.as_view(), name='how_to'),
    path('terms/', TermsView.as_view(), name='terms'),
    path('privacy/', PrivacyView.as_view(), name='privacy'),
]