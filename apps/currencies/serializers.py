from rest_framework import serializers
from .models import Currency, ExchangeRate


class CurrencySerializer(serializers.ModelSerializer):
    """Valyuta serializer"""
    
    class Meta:
        model = Currency
        fields = ['id', 'code', 'name', 'symbol', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ExchangeRateSerializer(serializers.ModelSerializer):
    """Valyuta kursi serializer"""
    currency = CurrencySerializer(read_only=True)
    
    class Meta:
        model = ExchangeRate
        fields = ['id', 'currency', 'base_currency', 'rate', 'timestamp', 'source']
        read_only_fields = ['id', 'timestamp']


class ExchangeRateListSerializer(serializers.Serializer):
    """Barcha kurslar ro'yxati uchun serializer"""
    base_currency = serializers.CharField()
    last_updated = serializers.DateTimeField()
    rates = ExchangeRateSerializer(many=True)


class ConvertCurrencySerializer(serializers.Serializer):
    """Valyuta konvertatsiya qilish uchun serializer"""
    amount = serializers.DecimalField(max_digits=20, decimal_places=2, min_value=0.01)
    from_currency = serializers.CharField(max_length=3)
    to_currency = serializers.CharField(max_length=3)
    
    def validate_from_currency(self, value):
        """from_currency validatsiyasi"""
        if not Currency.objects.filter(code=value.upper(), is_active=True).exists():
            raise serializers.ValidationError(f"Currency '{value}' not found or inactive")
        return value.upper()
    
    def validate_to_currency(self, value):
        """to_currency validatsiyasi"""
        if not Currency.objects.filter(code=value.upper(), is_active=True).exists():
            raise serializers.ValidationError(f"Currency '{value}' not found or inactive")
        return value.upper()


class ConvertCurrencyResponseSerializer(serializers.Serializer):
    """Konvertatsiya natijasi"""
    amount = serializers.DecimalField(max_digits=20, decimal_places=2)
    from_currency = serializers.CharField()
    to_currency = serializers.CharField()
    rate = serializers.DecimalField(max_digits=20, decimal_places=6)
    result = serializers.DecimalField(max_digits=20, decimal_places=2)
    timestamp = serializers.DateTimeField()