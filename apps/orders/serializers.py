from rest_framework import serializers
from django.db import transaction
from django.utils import timezone
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    total_price = serializers.DecimalField(max_digits=10, decimal_places=0, read_only=True)
    
    class Meta:
        model = OrderItem
        fields = ['id', 'name', 'quantity', 'unit_price', 'total_price']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = Order
        fields = '__all__'


class OrderCreateSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    
    class Meta:
        model = Order
        fields = ['customer', 'notes', 'items']
    
    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop('items')
        total = sum(item['quantity'] * item['unit_price'] for item in items_data)
        validated_data['total_amount'] = total
        
        order = Order.objects.create(**validated_data)
        for item_data in items_data:
            OrderItem.objects.create(order=order, **item_data)
        
        order.customer.update_metrics()
        return order


class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['status']
    
    def update(self, instance, validated_data):
        new_status = validated_data.get('status')
        if new_status == Order.Status.COMPLETED:
            instance.completed_at = timezone.now()
        instance.status = new_status
        instance.save()
        if new_status == Order.Status.COMPLETED:
            instance.customer.update_metrics()
        return instance
