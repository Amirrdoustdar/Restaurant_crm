from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/customers/', include('apps.customers.urls')),
    path('api/v1/orders/', include('apps.orders.urls')),
    path('api/v1/segments/', include('apps.segments.urls')),
    path('api/v1/campaigns/', include('apps.campaigns.urls')),
]
