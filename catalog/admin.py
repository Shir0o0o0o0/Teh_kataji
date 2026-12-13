from django.contrib import admin

from .models import TeaProduct


@admin.register(TeaProduct)
class TeaProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'cost_price', 'stock', 'is_featured', 'is_active')
    list_filter = ('category', 'tea_type', 'is_featured', 'is_active')
    search_fields = ('name', 'origin', 'tasting_notes')
    prepopulated_fields = {'slug': ('name',)}
