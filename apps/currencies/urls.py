from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'currencies', views.CurrencyViewSet, basename='currency')

urlpatterns = [
    # Router URLs
    path('', include(router.urls)),
    
    # Custom endpoints
    path('rates/', views.get_exchange_rates, name='exchange-rates'),
    path('convert/', views.convert_currency, name='convert-currency'),
    path('rates/history/', views.get_currency_history, name='currency-history'),
    
    # Admin endpoints
    path('admin/rates/update/', views.update_rates_manually, name='update-rates'),
]