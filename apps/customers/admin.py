from django.contrib import admin
from .models import Customer

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['id', 'phone', 'first_name', 'last_name', 'total_orders', 'total_spent']
    search_fields = ['phone', 'first_name', 'last_name']
