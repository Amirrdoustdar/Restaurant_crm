from django.db import models
from django.core.validators import RegexValidator
from django.utils import timezone


class Customer(models.Model):
    phone = models.CharField(
        max_length=15,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^09\d{9}$',
                message='Phone must be a valid Iranian mobile number'
            )
        ],
        db_index=True
    )
    email = models.EmailField(blank=True, null=True, db_index=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    
    total_orders = models.PositiveIntegerField(default=0)
    total_spent = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    average_order_value = models.DecimalField(max_digits=10, decimal_places=0, default=0)
    first_order_date = models.DateTimeField(null=True, blank=True)
    last_order_date = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.phone})"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def days_since_last_order(self):
        if not self.last_order_date:
            return None
        delta = timezone.now() - self.last_order_date
        return delta.days
    
    def update_metrics(self):
        from apps.orders.models import Order
        
        orders = Order.objects.filter(customer=self, status=Order.Status.COMPLETED)
        aggregates = orders.aggregate(
            total=models.Count('id'),
            sum_amount=models.Sum('total_amount'),
            first_date=models.Min('created_at'),
            last_date=models.Max('created_at')
        )
        
        self.total_orders = aggregates['total'] or 0
        self.total_spent = aggregates['sum_amount'] or 0
        self.first_order_date = aggregates['first_date']
        self.last_order_date = aggregates['last_date']
        
        if self.total_orders > 0:
            self.average_order_value = self.total_spent / self.total_orders
        
        self.save()
