from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from django.utils import timezone
from .models import Currency, ExchangeRate
from .serializers import (
    CurrencySerializer, 
    ExchangeRateSerializer,
    ExchangeRateListSerializer,
    ConvertCurrencySerializer,
    ConvertCurrencyResponseSerializer
)
from .services import CurrencyService


class CurrencyViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Valyutalar ro'yxati (Read-only)
    
    GET /api/currencies/ - Barcha valyutalar
    GET /api/currencies/{id}/ - Bitta valyuta
    """
    queryset = Currency.objects.filter(is_active=True)
    serializer_class = CurrencySerializer
    permission_classes = [AllowAny]


@api_view(['GET'])
@permission_classes([AllowAny])
def get_exchange_rates(request):
    """
    Barcha valyuta kurslarini olish
    
    GET /api/rates/
    
    Response:
    {
        "base_currency": "UZS",
        "last_updated": "2026-01-06T12:00:00Z",
        "rates": [
            {
                "id": 1,
                "currency": {
                    "code": "USD",
                    "name": "US Dollar",
                    "symbol": "$"
                },
                "rate": 12750.50,
                "timestamp": "2026-01-06T12:00:00Z"
            },
            ...
        ]
    }
    """
    try:
        service = CurrencyService()
        latest_rates = service.get_latest_rates()
        
        if not latest_rates:
            return Response(
                {'detail': 'No exchange rates found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Eng so'nggi yangilanish vaqti
        last_updated = max(rate.timestamp for rate in latest_rates)
        
        response_data = {
            'base_currency': 'UZS',
            'last_updated': last_updated,
            'rates': ExchangeRateSerializer(latest_rates, many=True).data
        }
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'detail': f'Failed to fetch exchange rates: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def convert_currency(request):
    """
    Valyuta konvertatsiyasi
    
    POST /api/convert/
    
    Request:
    {
        "amount": 100,
        "from_currency": "USD",
        "to_currency": "UZS"
    }
    
    Response:
    {
        "amount": 100,
        "from_currency": "USD",
        "to_currency": "UZS",
        "rate": 12750.50,
        "result": 1275050.00,
        "timestamp": "2026-01-06T12:00:00Z"
    }
    """
    serializer = ConvertCurrencySerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        service = CurrencyService()
        result = service.convert_currency(
            amount=serializer.validated_data['amount'],
            from_currency=serializer.validated_data['from_currency'],
            to_currency=serializer.validated_data['to_currency']
        )
        
        if not result:
            return Response(
                {'detail': 'Failed to convert currency'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        response_serializer = ConvertCurrencyResponseSerializer(result)
        return Response(response_serializer.data, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'detail': f'Conversion error: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def get_currency_history(request):
    """
    Valyuta kurslari tarixi
    
    GET /api/rates/history/?currency=USD&days=7
    
    Response:
    {
        "currency": "USD",
        "base_currency": "UZS",
        "history": [
            {
                "date": "2026-01-06",
                "rate": 12750.50
            },
            ...
        ]
    }
    """
    currency_code = request.query_params.get('currency', 'USD')
    days = int(request.query_params.get('days', 7))
    
    try:
        service = CurrencyService()
        history = service.get_currency_history(currency_code, days)
        
        if history is None:
            return Response(
                {'detail': f'Currency {currency_code} not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Tarixni formatlash
        history_data = []
        for rate in history:
            history_data.append({
                'date': rate.timestamp.date().isoformat(),
                'rate': float(rate.rate)
            })
        
        response_data = {
            'currency': currency_code.upper(),
            'base_currency': 'UZS',
            'history': history_data
        }
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'detail': f'Failed to get history: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAdminUser])
def update_rates_manually(request):
    """
    Kurslarni qo'lda yangilash (Admin faqat)
    
    POST /api/admin/rates/update/
    
    Response:
    {
        "status": "success",
        "message": "Exchange rates updated successfully",
        "updated_currencies": ["USD", "EUR", "RUB", "CNY"],
        "timestamp": "2026-01-06T12:00:00Z"
    }
    """
    try:
        service = CurrencyService()
        result = service.update_exchange_rates()
        
        if result['success']:
            return Response({
                'status': 'success',
                'message': 'Exchange rates updated successfully',
                'updated_currencies': result['updated_currencies'],
                'errors': result.get('errors', []),
                'timestamp': result['timestamp']
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'status': 'error',
                'message': result.get('error', 'Unknown error')
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        return Response(
            {'detail': f'Update failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )