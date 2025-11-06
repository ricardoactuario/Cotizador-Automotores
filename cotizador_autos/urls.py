from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    path('SegurodeAutomotores/', views.CotizadorA, name='SA'),
    path('favicon.ico', RedirectView.as_view(url='/static/favicon.ico')),
]
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)