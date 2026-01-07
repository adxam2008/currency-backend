import requests
from decimal import Decimal
from django.conf import settings
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class ExchangeRateAPIClient:
    """
    exchangerate-api.com bilan ishlash uchun client
    Bepul API: https://www.exchangerate-api.com/
    """
    
    def __init__(self):
        self.api_key = settings.EXCHANGE_RATE_API_KEY
        self.base_url = settings.EXCHANGE_RATE_API_URL
        
    def get_rates(self, base_currency: str = 'USD') -> Optional[Dict]:
        """
        Barcha valyuta kurslarini olish
        
        Args:
            base_currency: Asosiy valyuta (default: USD)
            
        Returns:
            Dict: Kurslar ma'lumoti yoki None
        """
        try:
            url = f"{self.base_url}{self.api_key}/latest/{base_currency}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('result') == 'success':
                return {
                    'base': data.get('base_code'),
                    'rates': data.get('conversion_rates', {}),
                    'timestamp': data.get('time_last_update_unix')
                }
            else:
                logger.error(f"API error: {data.get('error-type')}")
                return None
                
        except requests.RequestException as e:
            logger.error(f"Failed to fetch exchange rates: {str(e)}")
            return None
    
    def convert(self, amount: Decimal, from_currency: str, to_currency: str) -> Optional[Decimal]:
        """
        Valyuta konvertatsiyasi
        
        Args:
            amount: Miqdor
            from_currency: Qaysi valyutadan
            to_currency: Qaysi valyutaga
            
        Returns:
            Decimal: Konvertatsiya qilingan summa yoki None
        """
        try:
            url = f"{self.base_url}{self.api_key}/pair/{from_currency}/{to_currency}/{amount}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('result') == 'success':
                return Decimal(str(data.get('conversion_result')))
            else:
                logger.error(f"Conversion error: {data.get('error-type')}")
                return None
                
        except requests.RequestException as e:
            logger.error(f"Failed to convert currency: {str(e)}")
            return None
    
    def get_uzs_rates(self) -> Optional[Dict]:
        """
        UZS ga nisbatan barcha kurslarni olish
        
        USD → UZS: 12750
        EUR → UZS: 13950
        RUB → UZS: 135
        CNY → UZS: 1785
        
        Returns:
            Dict: {currency_code: rate_to_uzs}
        """
        try:
            # USD dan UZS kursini olamiz
            usd_data = self.get_rates('USD')
            if not usd_data:
                return None
            
            # USD → UZS kursini olamiz (taxminan 12750)
            # Agar API UZS ni qo'llab-quvvatlamasa, static qiymat ishlatamiz
            uzs_rate = usd_data['rates'].get('UZS', 12750)
            
            # Har bir valyutaning UZS ga nisbatan kursini hisoblaymiz
            rates = {}
            target_currencies = ['USD', 'EUR', 'RUB', 'CNY']
            
            for currency in target_currencies:
                if currency == 'USD':
                    rates['USD'] = Decimal(str(uzs_rate))
                else:
                    # Masalan: EUR/USD * USD/UZS = EUR/UZS
                    eur_to_usd = usd_data['rates'].get(currency)
                    if eur_to_usd:
                        rates[currency] = Decimal(str(uzs_rate)) / Decimal(str(eur_to_usd))
            
            return rates
            
        except Exception as e:
            logger.error(f"Failed to get UZS rates: {str(e)}")
            # Fallback - static rates
            return {
                'USD': Decimal('12750.00'),
                'EUR': Decimal('13950.00'),
                'RUB': Decimal('135.00'),
                'CNY': Decimal('1785.00'),
            }