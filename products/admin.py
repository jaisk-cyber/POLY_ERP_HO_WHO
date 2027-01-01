from django.contrib import admin
from .models import Product

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    # Replaced 'family' with 'core_group' and added warehouse/available stock for better visibility
    list_display = ("code", "name", "core_group", "grade", "warehouse", "status", "updated_at")
    
    # Restored and updated search fields so you can look up items quickly
    # search_fields = ("code", "name", "core_group", "brand", "manufacturer", "batch_lot_number")
    search_fields = ("code", "name", "core_group")

    
    # Replaced 'family' filter with 'core_group' to cleanly slice your inventory data
    list_filter = ("core_group", "condition", "status", "warehouse")
