from celery import shared_task
from .services import CurrencyService
import logging

logger = logging.getLogger(__name__)


@shared_task
def update_exchange_rates_task():
    """
    Valyuta kurslarini avtomatik yangilash
    Har soatda ishga tushadi (celery beat orqali)
    """
    logger.info("Starting exchange rates update task...")
    
    service = CurrencyService()
    result = service.update_exchange_rates()
    
    if result['success']:
        logger.info(f"Exchange rates updated successfully: {result['updated_currencies']}")
    else:
        logger.error(f"Failed to update exchange rates: {result.get('error')}")
    
    return result