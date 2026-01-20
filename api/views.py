# views.py - COMPLETELY FIXED VERSION
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone

# FIXED: Import from current app (api) - NOT from content
from .models import Product, Order, Category, Content, PageView, UserEvent, SEOSettings, SEOContent


# ==================== SERIALIZERS ====================

def user_to_dict(user):
    return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'is_admin': user.is_staff,
    }


def product_to_dict(product):
    return {
        'id': product.id,
        'name': product.name,
        'description': product.description,
        'price': float(product.price),
        'image': product.image,
        'category': product.category,
        'stock': product.stock,
        'in_stock': product.in_stock,
        'slug': product.slug,
        'meta_title': product.meta_title,
        'meta_description': product.meta_description,
        'view_count': product.view_count,
        'created_at': product.created_at.isoformat(),
        'updated_at': product.updated_at.isoformat(),
    }


def order_to_dict(order):
    return {
        'id': order.id,
        'user_id': order.user.id,
        'items': order.items,
        'total': float(order.total),
        'status': order.status,
        'payment_status': order.payment_status,
        'shipping_address': order.shipping_address,
        'created_at': order.created_at.isoformat(),
        'updated_at': order.updated_at.isoformat(),
    }


def content_to_dict(content):
    return {
        'id': content.id,
        'title': content.title,
        'slug': content.slug,
        'excerpt': content.excerpt,
        'content': content.content,
        'author': content.author.username,
        'status': content.status,
        'published_date': content.published_date.isoformat() if content.published_date else None,
        'featured_image': content.featured_image.url if content.featured_image else None,
        'meta_title': content.meta_title,
        'meta_description': content.meta_description,
        'view_count': content.view_count,
        'created_at': content.created_at.isoformat(),
    }


# ==================== BASIC API ENDPOINTS ====================

@api_view(['GET'])
def api_overview(request):
    """Show all available API endpoints"""
    api_urls = {
        'Test API': '/api/test/',
        'Health Check': '/api/health/',
        'Products': '/api/products/',
        'Content': '/api/content/',
        'Categories': '/api/categories/',
        'Auth - Login': '/api/auth/login/',
        'Auth - Register': '/api/auth/register/',
        'Auth - User': '/api/auth/user/',
        'Auth - Logout': '/api/auth/logout/',
        'Orders - Create': '/api/orders/',
        'Orders - My Orders': '/api/orders/my-orders/',
        'Analytics': '/api/analytics/overview/',
        'SEO Settings': '/api/seo/settings/',
        'Admin': '/admin/',
        'API Documentation': '/api/swagger/',
    }
    return Response(api_urls)


@api_view(['GET'])
def test_api(request):
    """Test if Django is working"""
    return Response({
        'message': 'Django backend is working! 🎉',
        'status': 'success'
    })


@api_view(['GET'])
def health_check(request):
    """Check if API is healthy"""
    from django.db import connection
    from django.core.cache import cache

    # Check database
    try:
        connection.ensure_connection()
        db_status = 'healthy'
    except:
        db_status = 'unhealthy'

    return Response({
        'status': 'healthy',
        'database': db_status,
        'timestamp': timezone.now().isoformat()
    })


# ==================== AUTH ENDPOINTS ====================

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """User login"""
    email = request.data.get('email')
    password = request.data.get('password')

    try:
        # Find user by email
        user = User.objects.get(email=email)
        # Authenticate with username and password
        user = authenticate(username=user.username, password=password)

        if user:
            # Get or create authentication token
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                'user': user_to_dict(user),
                'access': token.key,
                'message': 'Login successful'
            })
        else:
            return Response({'error': 'Invalid password'}, status=400)
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=400)


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    """User registration"""
    username = request.data.get('username')
    email = request.data.get('email')
    password = request.data.get('password')

    # Check if user already exists
    if User.objects.filter(email=email).exists():
        return Response({'error': 'User with this email already exists'}, status=400)

    if User.objects.filter(username=username).exists():
        return Response({'error': 'Username already taken'}, status=400)

    # Create new user
    user = User.objects.create_user(
        username=username,
        email=email,
        password=password
    )

    # Create authentication token
    token = Token.objects.create(user=user)

    return Response({
        'user': user_to_dict(user),
        'access': token.key,
        'message': 'Registration successful'
    }, status=201)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_user_view(request):
    """Get current user info"""
    return Response(user_to_dict(request.user))


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """User logout"""
    try:
        # Delete the user's token
        request.user.auth_token.delete()
    except:
        pass

    return Response({'message': 'Logout successful'})


# ==================== PRODUCT ENDPOINTS ====================

@api_view(['GET'])
@permission_classes([AllowAny])
def product_list(request):
    """Get all products with optional filtering and pagination"""
    products = Product.objects.all()

    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__icontains=search_query)
        )

    # Filter by category
    category = request.GET.get('category', '')
    if category:
        products = products.filter(category__iexact=category)

    # Filter by stock
    in_stock = request.GET.get('in_stock')
    if in_stock:
        products = products.filter(stock__gt=0)

    # Pagination
    page_size = int(request.GET.get('page_size', 20))
    paginator = Paginator(products, page_size)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    product_list = [product_to_dict(product) for product in page_obj]

    return Response({
        'count': paginator.count,
        'total_pages': paginator.num_pages,
        'current_page': page_obj.number,
        'results': product_list,
        'next': page_obj.next_page_number() if page_obj.has_next() else None,
        'previous': page_obj.previous_page_number() if page_obj.has_previous() else None,
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def product_detail(request, pk):
    """Get single product by ID"""
    try:
        product = Product.objects.get(pk=pk)
        return Response(product_to_dict(product))
    except Product.DoesNotExist:
        return Response({'error': 'Product not found'}, status=404)


# ==================== CONTENT ENDPOINTS ====================

@api_view(['GET'])
@permission_classes([AllowAny])
def content_list(request):
    """Get all published content"""
    try:
        contents = Content.objects.filter(status='published')
        content_list = [content_to_dict(content) for content in contents]
        return Response(content_list)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([AllowAny])
def content_detail(request, slug):
    """Get content by slug"""
    try:
        content = Content.objects.get(slug=slug, status='published')
        return Response(content_to_dict(content))
    except Content.DoesNotExist:
        return Response({'error': 'Content not found'}, status=404)


@api_view(['GET'])
@permission_classes([AllowAny])
def category_list(request):
    """Get all categories"""
    try:
        categories = Category.objects.all()
        category_list = [
            {
                'id': cat.id,
                'name': cat.name,
                'slug': cat.slug,
                'description': cat.description,
            }
            for cat in categories
        ]
        return Response(category_list)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ==================== ORDER ENDPOINTS ====================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_order(request):
    """Create new order"""
    try:
        order = Order.objects.create(
            user=request.user,
            items=request.data.get('items', []),
            total=request.data.get('total', 0),
            shipping_address=request.data.get('shipping_address', {})
        )
        return Response(order_to_dict(order), status=201)
    except Exception as e:
        return Response({'error': str(e)}, status=400)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_orders(request):
    """Get current user's orders"""
    orders = Order.objects.filter(user=request.user)
    order_list = [order_to_dict(order) for order in orders]
    return Response(order_list)


# ==================== ANALYTICS ENDPOINTS ====================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_overview(request):
    """Get basic analytics overview (admin only)"""
    if not request.user.is_staff:
        return Response({'error': 'Permission denied'}, status=403)

    try:
        data = {
            'total_users': User.objects.count(),
            'total_products': Product.objects.count(),
            'total_orders': Order.objects.count(),
            'total_content': Content.objects.filter(status='published').count(),
        }
        return Response(data)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ==================== SEO ENDPOINTS ====================

@api_view(['GET'])
@permission_classes([AllowAny])
def seo_settings(request):
    """Get SEO settings"""
    try:
        settings = SEOSettings.objects.first()
        if settings:
            data = {
                'site_name': settings.site_name,
                'meta_title': settings.meta_title,
                'meta_description': settings.meta_description,
            }
        else:
            data = {
                'site_name': 'CocoPeaty',
                'meta_title': 'CocoPeaty - Your Coconut Products',
                'meta_description': 'Best coconut products online',
            }
        return Response(data)
    except:
        return Response({})


# ==================== UTILITY FUNCTIONS ====================

def get_client_ip(request):
    """Get client IP address"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip