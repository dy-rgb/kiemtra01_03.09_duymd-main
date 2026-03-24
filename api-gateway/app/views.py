import logging
import json
import requests
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator

logger = logging.getLogger(__name__)

# Service URLs (will be accessed via Docker container names)
LAPTOP_SERVICE_URL = 'http://laptop-service:8000/api/laptops/'
MOBILE_SERVICE_URL = 'http://mobile-service:8000/api/mobiles/'
STAFF_SERVICE_URL = 'http://staff-service:8000/api/staff/'
IMPORT_SERVICE_URL = 'http://staff-service:8000/api/import/'
CUSTOMER_SERVICE_URL = 'http://customer-service:8000/api/'
CART_SERVICE_URL = 'http://cart-service:8000/api/carts/'

# For local development (when not using Docker)
LOCAL_LAPTOP_SERVICE_URL = 'http://localhost:8001/api/laptops/'
LOCAL_MOBILE_SERVICE_URL = 'http://localhost:8002/api/mobiles/'
LOCAL_STAFF_SERVICE_URL = 'http://localhost:8003/api/staff/'
LOCAL_CUSTOMER_SERVICE_URL = 'http://localhost:8004/api/'

TIMEOUT = 10


def get_service_url(service_type='laptop', is_local=False):
    """Get service URL based on type and environment"""
    base_urls = {
        'laptop': LOCAL_LAPTOP_SERVICE_URL if is_local else LAPTOP_SERVICE_URL,
        'mobile': LOCAL_MOBILE_SERVICE_URL if is_local else MOBILE_SERVICE_URL,
        'staff': LOCAL_STAFF_SERVICE_URL if is_local else STAFF_SERVICE_URL,
        'customer': LOCAL_CUSTOMER_SERVICE_URL if is_local else CUSTOMER_SERVICE_URL,
    }
    return base_urls.get(service_type, '')


@require_http_methods(['GET'])
def index(request):
    """Home page with navigation to staff/customer interfaces"""
    context = {
        'title': 'API Gateway - E-Commerce System',
        'services': [
            {'name': 'Staff Interface', 'url': '/gateway/staff/', 'icon': '👷'},
            {'name': 'Customer Interface', 'url': '/gateway/customer/', 'icon': '🛍️'},
            {'name': 'Admin Panel', 'url': '/admin/', 'icon': '⚙️'},
        ]
    }
    return render(request, 'index.html', context)


@require_http_methods(['GET', 'POST'])
def staff_dashboard(request):
    """Staff interface to view and update product inventory"""
    logger.info(f"Staff dashboard accessed - Method: {request.method}")
    
    products = {'laptops': [], 'mobiles': []}
    errors = {}
    
    try:
        # Fetch laptops
        try:
            response = requests.get(LAPTOP_SERVICE_URL, timeout=TIMEOUT)
            response.raise_for_status()
            laptops = response.json()
            if isinstance(laptops, list):
                products['laptops'] = laptops
            elif isinstance(laptops, dict) and 'results' in laptops:
                products['laptops'] = laptops['results']
            logger.info(f"Fetched {len(products['laptops'])} laptops")
        except requests.RequestException as e:
            errors['laptop'] = str(e)
            logger.warning(f"Failed to fetch laptops: {e}")
        
        # Fetch mobiles
        try:
            response = requests.get(MOBILE_SERVICE_URL, timeout=TIMEOUT)
            response.raise_for_status()
            mobiles = response.json()
            if isinstance(mobiles, list):
                products['mobiles'] = mobiles
            elif isinstance(mobiles, dict) and 'results' in mobiles:
                products['mobiles'] = mobiles['results']
            logger.info(f"Fetched {len(products['mobiles'])} mobiles")
        except requests.RequestException as e:
            errors['mobile'] = str(e)
            logger.warning(f"Failed to fetch mobiles: {e}")
    
    except Exception as e:
        logger.error(f"Error in staff_dashboard: {e}")
        errors['general'] = str(e)
    
    context = {
        'title': 'Staff Dashboard - Inventory Management',
        'products': products,
        'errors': errors,
        'total_laptops': len(products['laptops']),
        'total_mobiles': len(products['mobiles']),
    }
    
    return render(request, 'staff.html', context)


@require_http_methods(['POST'])
def update_stock(request):
    """Update product stock (called via AJAX from staff.html)"""
    try:
        data = json.loads(request.body)
        service_type = data.get('service_type')
        product_id = data.get('product_id')
        new_quantity = data.get('quantity')
        reason = data.get('reason', 'Manual update from gateway')
        
        logger.info(f"Update stock request: {service_type} ID:{product_id} Qty:{new_quantity}")
        
        # Determine which service to call
        if service_type == 'laptop':
            url = LAPTOP_SERVICE_URL
        elif service_type == 'mobile':
            url = MOBILE_SERVICE_URL
        else:
            return JsonResponse({'success': False, 'error': 'Invalid service type'}, status=400)
        
        # Update via service API
        update_url = f"{url}{product_id}/"
        update_data = {'stock_quantity': new_quantity}
        
        response = requests.patch(update_url, json=update_data, timeout=TIMEOUT)
        response.raise_for_status()
        
        logger.info(f"Stock updated successfully: {service_type} ID:{product_id}")
        return JsonResponse({'success': True, 'data': response.json()})
    
    except json.JSONDecodeError:
        logger.warning("Invalid JSON in update_stock request")
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    except requests.RequestException as e:
        logger.error(f"Service error in update_stock: {e}")
        return JsonResponse({'success': False, 'error': str(e)}, status=424)
    except Exception as e:
        logger.error(f"Error in update_stock: {e}")
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_http_methods(['GET', 'POST'])
def customer_interface(request):
    """Customer interface for searching products and adding to cart"""
    logger.info(f"Customer interface accessed - Method: {request.method}")
    
    search_results = None
    query = None
    search_performed = False
    errors = {}
    
    if request.method == 'GET' and 'q' in request.GET:
        query = request.GET.get('q', '').strip()
        search_performed = True
        
        if len(query) < 2:
            errors['search'] = 'Search query must be at least 2 characters'
            logger.warning(f"Search query too short: '{query}'")
        else:
            try:
                logger.info(f"Performing search for: {query}")
                search_results = {'laptops': [], 'mobiles': [], 'total': 0}
                
                # Search laptops
                try:
                    response = requests.get(f"{LAPTOP_SERVICE_URL}?search={query}", timeout=TIMEOUT)
                    response.raise_for_status()
                    laptops = response.json()
                    if isinstance(laptops, list):
                        search_results['laptops'] = laptops
                    elif isinstance(laptops, dict) and 'results' in laptops:
                        search_results['laptops'] = laptops['results']
                    logger.info(f"Found {len(search_results['laptops'])} laptops")
                except requests.RequestException as e:
                    errors['laptop_search'] = str(e)
                    logger.warning(f"Failed to search laptops: {e}")
                
                # Search mobiles
                try:
                    response = requests.get(f"{MOBILE_SERVICE_URL}?search={query}", timeout=TIMEOUT)
                    response.raise_for_status()
                    mobiles = response.json()
                    if isinstance(mobiles, list):
                        search_results['mobiles'] = mobiles
                    elif isinstance(mobiles, dict) and 'results' in mobiles:
                        search_results['mobiles'] = mobiles['results']
                    logger.info(f"Found {len(search_results['mobiles'])} mobiles")
                except requests.RequestException as e:
                    errors['mobile_search'] = str(e)
                    logger.warning(f"Failed to search mobiles: {e}")
                
                search_results['total'] = len(search_results['laptops']) + len(search_results['mobiles'])
                logger.info(f"Search completed: total {search_results['total']} products")
            
            except Exception as e:
                logger.error(f"Error in customer search: {e}")
                errors['general'] = str(e)
    
    context = {
        'title': 'Customer Interface - Search & Shopping',
        'search_results': search_results,
        'query': query,
        'search_performed': search_performed,
        'errors': errors,
    }
    
    return render(request, 'customer.html', context)


@require_http_methods(['POST'])
def add_to_cart(request):
    """Add product to cart (called via AJAX from customer.html)"""
    try:
        data = json.loads(request.body)
        product_id = data.get('product_id')
        product_type = data.get('product_type')  # 'laptop' or 'mobile'
        quantity = data.get('quantity', 1)
        
        logger.info(f"Add to cart: {product_type} ID:{product_id} Qty:{quantity}")
        
        # This would typically save to session or call cart-service
        # For now, just return success
        return JsonResponse({
            'success': True,
            'message': f'{product_type.capitalize()} added to cart (ID: {product_id})',
            'product_id': product_id,
            'product_type': product_type,
            'quantity': quantity
        })
    
    except json.JSONDecodeError:
        logger.warning("Invalid JSON in add_to_cart request")
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        logger.error(f"Error in add_to_cart: {e}")
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_http_methods(['GET'])
def health_check(request):
    """Health check endpoint for the gateway"""
    health_status = {
        'gateway': 'healthy',
        'services': {}
    }
    
    # Check laptop service
    try:
        response = requests.get(LAPTOP_SERVICE_URL, timeout=5)
        health_status['services']['laptop'] = 'healthy' if response.status_code == 200 else 'unhealthy'
    except:
        health_status['services']['laptop'] = 'unavailable'
    
    # Check mobile service
    try:
        response = requests.get(MOBILE_SERVICE_URL, timeout=5)
        health_status['services']['mobile'] = 'healthy' if response.status_code == 200 else 'unhealthy'
    except:
        health_status['services']['mobile'] = 'unavailable'
    
    # Check staff service
    try:
        response = requests.get(STAFF_SERVICE_URL, timeout=5)
        health_status['services']['staff'] = 'healthy' if response.status_code == 200 else 'unhealthy'
    except:
        health_status['services']['staff'] = 'unavailable'
    
    logger.info(f"Health check: {health_status}")
    return JsonResponse(health_status)
