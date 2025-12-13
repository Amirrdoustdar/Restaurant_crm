# 🍕 Restaurant CRM + Campaign Automation

A production-ready CRM and Campaign Automation system for restaurants built with Django REST Framework.

## ✨ Features

- **Customer Management**: Track customers with behavioral metrics
- **Order Management**: Process orders with automatic metrics update
- **Smart Segmentation**: Segment customers based on behavior (inactive, new, VIP, at-risk)
- **Campaign Automation**: Execute marketing campaigns asynchronously with Celery
- **Real-time Stats**: Track campaign performance in real-time

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| Django 4.2 | Web Framework |
| Django REST Framework | API |
| PostgreSQL 15 | Database |
| Celery | Task Queue |
| Redis | Message Broker |
| Docker Compose | Containerization |

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose

### Installation

```bash
# Clone the repository
git clone https://github.com/Amirrdoustdar/Restaurant_crm.git
cd Restaurant_crm

# Start all services
docker-compose up -d --build

# Run migrations
docker-compose exec web python manage.py makemigrations customers orders segments campaigns
docker-compose exec web python manage.py migrate

# Create default segments
curl -X POST http://localhost:8000/api/v1/segments/create-defaults/
Verify Installation
Bash

# Check all services are running
docker-compose ps

# Test API
curl http://localhost:8000/api/v1/customers/
📡 API Endpoints
Customers
Method	Endpoint	Description
GET	/api/v1/customers/	List all customers
POST	/api/v1/customers/	Create a customer
GET	/api/v1/customers/{id}/	Get customer details
PUT	/api/v1/customers/{id}/	Update customer
DELETE	/api/v1/customers/{id}/	Delete customer
POST	/api/v1/customers/{id}/refresh_metrics/	Refresh metrics
Orders
Method	Endpoint	Description
GET	/api/v1/orders/	List all orders
POST	/api/v1/orders/	Create an order
GET	/api/v1/orders/{id}/	Get order details
PATCH	/api/v1/orders/{id}/status/	Update order status
Segments
Method	Endpoint	Description
GET	/api/v1/segments/	List all segments
POST	/api/v1/segments/	Create a segment
GET	/api/v1/segments/{id}/	Get segment details
GET	/api/v1/segments/{id}/customers/	Get segment customers
GET	/api/v1/segments/{id}/preview/	Preview segment
POST	/api/v1/segments/create-defaults/	Create default segments
Campaigns
Method	Endpoint	Description
GET	/api/v1/campaigns/	List all campaigns
POST	/api/v1/campaigns/	Create a campaign
GET	/api/v1/campaigns/{id}/	Get campaign details
POST	/api/v1/campaigns/{id}/schedule/	Schedule campaign
POST	/api/v1/campaigns/{id}/execute/	Execute immediately
GET	/api/v1/campaigns/{id}/stats/	Get statistics
GET	/api/v1/campaigns/{id}/messages/	Get messages
POST	/api/v1/campaigns/{id}/retry/	Retry failed messages
POST	/api/v1/campaigns/{id}/cancel/	Cancel campaign
📝 Usage Examples
Create a Customer
Bash

curl -X POST http://localhost:8000/api/v1/customers/ \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "09121234567",
    "first_name": "Ali",
    "last_name": "Rezaei",
    "email": "ali@example.com"
  }'
Create an Order
Bash

curl -X POST http://localhost:8000/api/v1/orders/ \
  -H "Content-Type: application/json" \
  -d '{
    "customer": 1,
    "items": [
      {"name": "Pizza", "quantity": 2, "unit_price": 150000},
      {"name": "Coca Cola", "quantity": 2, "unit_price": 15000}
    ]
  }'
Complete an Order
Bash

curl -X PATCH http://localhost:8000/api/v1/orders/1/status/ \
  -H "Content-Type: application/json" \
  -d '{"status": "completed"}'
Create a Campaign
Bash

curl -X POST http://localhost:8000/api/v1/campaigns/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Welcome Campaign",
    "segment": 2,
    "channel": "sms",
    "message_template": "Hello {first_name}! Thanks for joining us."
  }'
Execute a Campaign
Bash

curl -X POST http://localhost:8000/api/v1/campaigns/1/execute/
Check Campaign Stats
Bash

curl http://localhost:8000/api/v1/campaigns/1/stats/
🏗️ Architecture
text

┌─────────────────────────────────────────────────────────────┐
│                         API Layer                            │
│              (Django REST Framework ViewSets)                │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                      Service Layer                           │
│         (SegmentationService, CampaignService)              │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                       Data Layer                             │
│                  (Django ORM Models)                         │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                   Async Processing                           │
│                   (Celery Tasks)                             │
└─────────────────────────────────────────────────────────────┘
📁 Project Structure
text

restaurant_crm/
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── wsgi.py
├── apps/
│   ├── customers/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   ├── orders/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   ├── segments/
│   │   ├── models.py
│   │   ├── services.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   └── campaigns/
│       ├── models.py
│       ├── services.py
│       ├── tasks.py
│       ├── serializers.py
│       ├── views.py
│       └── urls.py
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
🧪 Running Tests
Bash

# Run all tests
docker-compose exec web pytest -v

# Run with coverage
docker-compose exec web pytest --cov=apps

# Run specific app tests
docker-compose exec web pytest apps/campaigns/ -v
🔧 Configuration
Environment Variables
Variable	Default	Description
DEBUG	True	Debug mode
SECRET_KEY	dev-secret-key	Django secret key
DB_HOST	db	Database host
REDIS_URL	redis://redis:6379/0	Redis URL
📊 Default Segments
Segment	Criteria
Inactive 30+ Days	No orders in 30+ days
New This Week	Registered in last 7 days
Top Spenders	5+ orders AND 1M+ spent
At Risk	3+ orders AND inactive 14+ days
🔍 Monitoring
Bash

# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f web
docker-compose logs -f celery_worker

# Check service status
docker-compose ps
🛑 Stopping Services
Bash

# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v
🤝 Contributing
Fork the repository
Create your feature branch (git checkout -b feature/amazing-feature)
Commit your changes (git commit -m 'Add amazing feature')
Push to the branch (git push origin feature/amazing-feature)
Open a Pull Request
📄 License
This project is licensed under the MIT License.

👤 Author
Amir Doustdar

GitHub: @Amirrdoustdar
