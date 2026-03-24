"""
Inter-service communication utilities for Customer Service
Handles REST API communication with Cart, Laptop, and Mobile services
"""
import requests
import logging
from django.conf import settings
import json

logger = logging.getLogger(__name__)


class ServiceCommunicationError(Exception):
    """Exception raised for inter-service communication errors"""
    pass


def initialize_customer_cart(customer):
    """
    Initialize an empty cart for a newly registered customer
    Calls cart-service API to create a cart entry
    
    Args:
        customer: Customer instance
        
    Returns:
        dict: Response from cart-service with cart_id
        
    Raises:
        ServiceCommunicationError: If the API call fails
    """
    cart_service_url = 'http://cart-service:8000'
    endpoint = f"{cart_service_url}/api/carts/initialize/"
    
    payload = {
        'customer_id': str(customer.id),
        'customer_email': customer.email,
        'customer_name': f"{customer.first_name} {customer.last_name}"
    }
    
    try:
        response = requests.post(
            endpoint,
            json=payload,
            timeout=10,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code in [200, 201]:
            logger.info(
                f"Successfully initialized cart for customer {customer.email}. "
                f"Status: {response.status_code}"
            )
            return {
                'success': True,
                'data': response.json(),
                'status_code': response.status_code
            }
        else:
            error_msg = f"Failed to initialize cart. Status: {response.status_code}, Response: {response.text}"
            logger.error(error_msg)
            raise ServiceCommunicationError(error_msg)
            
    except requests.exceptions.Timeout:
        error_msg = f"Timeout connecting to cart-service at {endpoint}"
        logger.error(error_msg)
        raise ServiceCommunicationError(error_msg)
    except requests.exceptions.ConnectionError:
        error_msg = f"Connection error to cart-service at {endpoint}"
        logger.error(error_msg)
        raise ServiceCommunicationError(error_msg)
    except requests.exceptions.RequestException as e:
        error_msg = f"Request error to cart-service: {str(e)}"
        logger.error(error_msg)
        raise ServiceCommunicationError(error_msg)
    except ValueError as e:
        error_msg = f"Invalid JSON response from cart-service: {str(e)}"
        logger.error(error_msg)
        raise ServiceCommunicationError(error_msg)


def search_products(query_text, service_type=None):
    """
    Search for products across Laptop and Mobile services
    Aggregates results from both services
    
    Args:
        query_text: Search query string
        service_type: 'laptop', 'mobile', or None for both
        
    Returns:
        dict: Aggregated search results from both services
        
    Raises:
        ServiceCommunicationError: If both services fail
    """
    results = {
        'query': query_text,
        'laptops': [],
        'mobiles': [],
        'total_results': 0
    }
    
    laptop_error = None
    mobile_error = None
    
    # Search laptop service if requested or if no specific service type
    if service_type is None or service_type == 'laptop':
        try:
            laptop_url = 'http://laptop-service:8000'
            endpoint = f"{laptop_url}/api/laptops/?search={query_text}"
            
            response = requests.get(
                endpoint,
                timeout=10,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                laptop_data = response.json()
                
                # Handle paginated response (if DRF pagination is used)
                if isinstance(laptop_data, dict) and 'results' in laptop_data:
                    results['laptops'] = laptop_data['results']
                elif isinstance(laptop_data, list):
                    results['laptops'] = laptop_data
                    
                logger.info(f"Found {len(results['laptops'])} laptops matching '{query_text}'")
            else:
                laptop_error = f"Laptop service returned status {response.status_code}"
                logger.warning(laptop_error)
                
        except Exception as e:
            laptop_error = str(e)
            logger.error(f"Error searching laptop service: {laptop_error}")
    
    # Search mobile service if requested or if no specific service type
    if service_type is None or service_type == 'mobile':
        try:
            mobile_url = 'http://mobile-service:8000'
            endpoint = f"{mobile_url}/api/mobiles/?search={query_text}"
            
            response = requests.get(
                endpoint,
                timeout=10,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                mobile_data = response.json()
                
                # Handle paginated response
                if isinstance(mobile_data, dict) and 'results' in mobile_data:
                    results['mobiles'] = mobile_data['results']
                elif isinstance(mobile_data, list):
                    results['mobiles'] = mobile_data
                    
                logger.info(f"Found {len(results['mobiles'])} mobiles matching '{query_text}'")
            else:
                mobile_error = f"Mobile service returned status {response.status_code}"
                logger.warning(mobile_error)
                
        except Exception as e:
            mobile_error = str(e)
            logger.error(f"Error searching mobile service: {mobile_error}")
    
    # Check if at least one service was successfully queried
    services_available = False
    if (service_type is None or service_type == 'laptop') and laptop_error is None:
        services_available = True
    if (service_type is None or service_type == 'mobile') and mobile_error is None:
        services_available = True
    
    if not services_available and service_type is None:
        error_msg = f"Failed to search both services. Laptop: {laptop_error}, Mobile: {mobile_error}"
        raise ServiceCommunicationError(error_msg)
    
    # Calculate total results
    results['total_results'] = len(results['laptops']) + len(results['mobiles'])
    results['errors'] = {
        'laptop_error': laptop_error,
        'mobile_error': mobile_error
    }
    
    return results


def get_product_details(service_type, product_id):
    """
    Get detailed information about a specific product
    
    Args:
        service_type: 'laptop' or 'mobile'
        product_id: ID of the product
        
    Returns:
        dict: Product details from the service
        
    Raises:
        ServiceCommunicationError: If the API call fails
    """
    if service_type == 'laptop':
        base_url = 'http://laptop-service:8000'
        endpoint = f"{base_url}/api/laptops/{product_id}/"
    elif service_type == 'mobile':
        base_url = 'http://mobile-service:8000'
        endpoint = f"{base_url}/api/mobiles/{product_id}/"
    else:
        raise ServiceCommunicationError(f"Unknown service type: {service_type}")
    
    try:
        response = requests.get(
            endpoint,
            timeout=10,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            return {
                'success': True,
                'data': response.json(),
                'service_type': service_type
            }
        else:
            error_msg = f"Failed to get product details. Status: {response.status_code}"
            logger.error(error_msg)
            raise ServiceCommunicationError(error_msg)
            
    except requests.exceptions.RequestException as e:
        error_msg = f"Error fetching product details: {str(e)}"
        logger.error(error_msg)
        raise ServiceCommunicationError(error_msg)
