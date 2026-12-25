# Create your views here.
from django.views.generic import TemplateView


class IndexView(TemplateView):
    template_name = 'pages/index.html'


class HowToView(TemplateView):
    template_name = 'pages/how_to.html'


class TermsView(TemplateView):
    template_name = 'pages/terms.html'


class PrivacyView(TemplateView):
    template_name = 'pages/privacy.html'
