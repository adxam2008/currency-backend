from django.contrib import admin
from .models import Currency, ExchangeRate


@admin.register(Currency)
class CurrencyAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'symbol', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['code', 'name']
    list_editable = ['is_active']
    ordering = ['code']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Asosiy ma\'lumotlar', {
            'fields': ('code', 'name', 'symbol', 'is_active')
        }),
        ('Vaqt ma\'lumotlari', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ExchangeRate)
class ExchangeRateAdmin(admin.ModelAdmin):
    list_display = ['currency', 'rate', 'base_currency', 'timestamp', 'source']
    list_filter = ['currency', 'base_currency', 'timestamp', 'source']
    search_fields = ['currency__code', 'currency__name']
    ordering = ['-timestamp']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
    
    fieldsets = (
        ('Valyuta ma\'lumotlari', {
            'fields': ('currency', 'base_currency', 'rate')
        }),
        ('Qo\'shimcha ma\'lumotlar', {
            'fields': ('source', 'timestamp')
        }),
    )
    
    def has_add_permission(self, request):
        # Faqat API orqali qo'shiladi
        return False