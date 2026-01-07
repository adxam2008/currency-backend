from decimal import Decimal
from django.utils import timezone
from typing import Dict, Optional, List
from .models import Currency, ExchangeRate
from utils.external_api import ExchangeRateAPIClient
import logging

logger = logging.getLogger(__name__)


class CurrencyService:
    """Valyuta kurslari bilan ishlash uchun servis"""
    
    def __init__(self):
        self.api_client = ExchangeRateAPIClient()
    
    def update_exchange_rates(self) -> Dict:
        """
        Tashqi API dan valyuta kurslarini olib, database ga saqlash
        
        Returns:
            Dict: Natija (success, updated_currencies, errors)
        """
        try:
            # UZS ga nisbatan kurslarni olamiz
            uzs_rates = self.api_client.get_uzs_rates()
            
            if not uzs_rates:
                return {
                    'success': False,
                    'error': 'Failed to fetch rates from API'
                }
            
            updated_currencies = []
            errors = []
            
            # Har bir aktiv valyuta uchun kursni saqlaymiz
            active_currencies = Currency.objects.filter(is_active=True)
            
            for currency in active_currencies:
                try:
                    rate = uzs_rates.get(currency.code)
                    
                    if rate:
                        # Yangi kurs yozuvini yaratamiz
                        ExchangeRate.objects.create(
                            currency=currency,
                            base_currency='UZS',
                            rate=rate,
                            timestamp=timezone.now(),
                            source='exchangerate-api'
                        )
                        updated_currencies.append(currency.code)
                        logger.info(f"Updated rate for {currency.code}: {rate}")
                    else:
                        errors.append(f"Rate not found for {currency.code}")
                        
                except Exception as e:
                    errors.append(f"Error updating {currency.code}: {str(e)}")
                    logger.error(f"Error updating {currency.code}: {str(e)}")
            
            return {
                'success': True,
                'updated_currencies': updated_currencies,
                'errors': errors,
                'timestamp': timezone.now()
            }
            
        except Exception as e:
            logger.error(f"Failed to update exchange rates: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_latest_rates(self) -> Optional[List[ExchangeRate]]:
        """
        Har bir valyuta uchun eng so'nggi kursni olish
        
        Returns:
            List[ExchangeRate]: Eng so'nggi kurslar ro'yxati
        """
        try:
            active_currencies = Currency.objects.filter(is_active=True)
            latest_rates = []
            
            for currency in active_currencies:
                latest_rate = ExchangeRate.objects.filter(
                    currency=currency
                ).order_by('-timestamp').first()
                
                if latest_rate:
                    latest_rates.append(latest_rate)
            
            return latest_rates
            
        except Exception as e:
            logger.error(f"Failed to get latest rates: {str(e)}")
            return None
    
    def convert_currency(self, amount: Decimal, from_currency: str, 
                        to_currency: str) -> Optional[Dict]:
        """
        Valyuta konvertatsiyasi
        
        Args:
            amount: Miqdor
            from_currency: Qaysi valyutadan (masalan: USD)
            to_currency: Qaysi valyutaga (masalan: UZS)
            
        Returns:
            Dict: Konvertatsiya natijasi
        """
        try:
            # Valyutalarni tekshirish
            from_curr = Currency.objects.filter(
                code=from_currency.upper(), 
                is_active=True
            ).first()
            
            to_curr = Currency.objects.filter(
                code=to_currency.upper(), 
                is_active=True
            ).first()
            
            if not from_curr or not to_curr:
                return None
            
            # Agar ikkalasi ham bir xil bo'lsa
            if from_currency.upper() == to_currency.upper():
                return {
                    'amount': amount,
                    'from_currency': from_currency.upper(),
                    'to_currency': to_currency.upper(),
                    'rate': Decimal('1.0'),
                    'result': amount,
                    'timestamp': timezone.now()
                }
            
            # Eng so'nggi kurslarni olamiz
            from_rate = ExchangeRate.objects.filter(
                currency=from_curr
            ).order_by('-timestamp').first()
            
            to_rate = ExchangeRate.objects.filter(
                currency=to_curr
            ).order_by('-timestamp').first()
            
            if not from_rate or not to_rate:
                # Agar database da kurs bo'lmasa, API dan olamiz
                result = self.api_client.convert(amount, from_currency, to_currency)
                if result:
                    return {
                        'amount': amount,
                        'from_currency': from_currency.upper(),
                        'to_currency': to_currency.upper(),
                        'rate': result / amount,
                        'result': result,
                        'timestamp': timezone.now()
                    }
                return None
            
            # Konvertatsiya: amount * (to_rate / from_rate)
            # Masalan: 100 USD → UZS
            # 100 * (12750 / 1) = 1,275,000 UZS
            
            if from_currency.upper() == 'UZS':
                # UZS dan boshqa valyutaga
                rate = Decimal('1') / to_rate.rate
                result = amount * rate
            elif to_currency.upper() == 'UZS':
                # Boshqa valyutadan UZS ga
                rate = from_rate.rate
                result = amount * rate
            else:
                # Ikki xil valyuta orasida (UZS orqali)
                rate = from_rate.rate / to_rate.rate
                result = amount * rate
            
            return {
                'amount': amount,
                'from_currency': from_currency.upper(),
                'to_currency': to_currency.upper(),
                'rate': rate,
                'result': result,
                'timestamp': timezone.now()
            }
            
        except Exception as e:
            logger.error(f"Failed to convert currency: {str(e)}")
            return None
    
    def get_currency_history(self, currency_code: str, days: int = 7) -> Optional[List]:
        """
        Valyuta kurslari tarixi
        
        Args:
            currency_code: Valyuta kodi (USD, EUR, ...)
            days: Necha kunlik tarix (default: 7)
            
        Returns:
            List: Tarixiy kurslar
        """
        try:
            currency = Currency.objects.filter(
                code=currency_code.upper()
            ).first()
            
            if not currency:
                return None
            
            start_date = timezone.now() - timezone.timedelta(days=days)
            
            rates = ExchangeRate.objects.filter(
                currency=currency,
                timestamp__gte=start_date
            ).order_by('-timestamp')
            
            return list(rates)
            
        except Exception as e:
            logger.error(f"Failed to get currency history: {str(e)}")
            return None