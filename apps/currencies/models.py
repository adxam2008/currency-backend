from django.db import models
from django.utils import timezone


class Currency(models.Model):
    """Valyuta modeli (USD, EUR, RUB, CNY)"""
    code = models.CharField(max_length=3, unique=True, verbose_name="Valyuta kodi")
    name = models.CharField(max_length=100, verbose_name="Valyuta nomi")
    symbol = models.CharField(max_length=10, verbose_name="Valyuta belgisi")
    is_active = models.BooleanField(default=True, verbose_name="Aktiv")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan vaqt")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Yangilangan vaqt")

    class Meta:
        db_table = 'currencies'
        verbose_name = 'Valyuta'
        verbose_name_plural = 'Valyutalar'
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name}"


class ExchangeRate(models.Model):
    """Valyuta kurslari modeli"""
    currency = models.ForeignKey(
        Currency,
        on_delete=models.CASCADE,
        related_name='rates',
        verbose_name="Valyuta"
    )
    base_currency = models.CharField(
        max_length=3,
        default='UZS',
        verbose_name="Asosiy valyuta"
    )
    rate = models.DecimalField(
        max_digits=20,
        decimal_places=6,
        verbose_name="Kurs"
    )
    timestamp = models.DateTimeField(default=timezone.now, verbose_name="Vaqt")
    source = models.CharField(
        max_length=100,
        default='exchangerate-api',
        verbose_name="Manba"
    )

    class Meta:
        db_table = 'exchange_rates'
        verbose_name = 'Valyuta kursi'
        verbose_name_plural = 'Valyuta kurslari'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['currency', '-timestamp']),
            models.Index(fields=['timestamp']),
        ]

    def __str__(self):
        return f"{self.currency.code} = {self.rate} {self.base_currency} ({self.timestamp})"