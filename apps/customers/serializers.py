from rest_framework import serializers
from .models import Customer


class CustomerSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    days_since_last_order = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Customer
        fields = '__all__'
        read_only_fields = ['total_orders', 'total_spent', 'average_order_value',
                           'first_order_date', 'last_order_date', 'created_at', 'updated_at']


class CustomerListSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    
    class Meta:
        model = Customer
        fields = ['id', 'phone', 'full_name', 'total_orders', 'total_spent', 'last_order_date']
