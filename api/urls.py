from django.urls import path
from . import views

urlpatterns = [
    # Basic endpoints
    path('', views.api_overview, name='api-overview'),
    path('test/', views.test_api, name='test-api'),
    path('health/', views.health_check, name='health-check'),

    # Auth endpoints
    path('auth/login/', views.login_view, name='login'),
    path('auth/register/', views.register_view, name='register'),
    path('auth/user/', views.current_user_view, name='current-user'),
    path('auth/logout/', views.logout_view, name='logout'),

    # Product endpoints
    path('products/', views.product_list, name='product-list'),
    path('products/<int:pk>/', views.product_detail, name='product-detail'),

    # Content endpoints (simplified for now)
    path('content/', views.content_list, name='content-list'),
    path('content/<slug:slug>/', views.content_detail, name='content-detail'),
    path('categories/', views.category_list, name='category-list'),

    # Order endpoints
    path('orders/', views.create_order, name='create-order'),
    path('orders/my-orders/', views.my_orders, name='my-orders'),

    # Analytics endpoints
    path('analytics/overview/', views.analytics_overview, name='analytics-overview'),

    # SEO endpoints
    path('seo/settings/', views.seo_settings, name='seo-settings'),
]