"""
Inter-service communication utilities for Staff Service
Handles REST API communication with Laptop and Mobile services
"""
import requests
import logging
from django.conf import settings

logger = logging.getLogger(__name__)


class InterServiceCommunicationError(Exception):
    """Exception raised for inter-service communication errors"""
    pass


def get_service_url(service_type):
    """Get the base URL for a service"""
    service_urls = {
        'laptop': 'http://laptop-service:8000',
        'mobile': 'http://mobile-service:8000',
    }
    return service_urls.get(service_type)


def update_product_stock(service_type, product_id, quantity):
    """
    Update product stock in Laptop or Mobile service
    
    Args:
        service_type: 'laptop' or 'mobile'
        product_id: ID of the product to update
        quantity: Quantity to add to stock
        
    Returns:
        dict: API response from the service
        
    Raises:
        InterServiceCommunicationError: If the API call fails
    """
    base_url = get_service_url(service_type)
    if not base_url:
        raise InterServiceCommunicationError(f"Unknown service type: {service_type}")

    # Construct the endpoint
    endpoint = f"{base_url}/api/{service_type}s/{product_id}/"
    
    # Prepare the payload - update stock quantity
    payload = {
        'stock_quantity': quantity
    }
    
    try:
        # Send PUT request to update stock
        response = requests.put(
            endpoint,
            json=payload,
            timeout=10,
            headers={'Content-Type': 'application/json'}
        )
        
        # Check if request was successful
        if response.status_code in [200, 201]:
            logger.info(
                f"Successfully updated stock for {service_type} product {product_id}. "
                f"Status: {response.status_code}"
            )
            return {
                'success': True,
                'data': response.json(),
                'status_code': response.status_code
            }
        else:
            error_msg = f"Failed to update stock. Status: {response.status_code}, Response: {response.text}"
            logger.error(error_msg)
            raise InterServiceCommunicationError(error_msg)
            
    except requests.exceptions.Timeout:
        error_msg = f"Timeout connecting to {service_type} service at {endpoint}"
        logger.error(error_msg)
        raise InterServiceCommunicationError(error_msg)
    except requests.exceptions.ConnectionError:
        error_msg = f"Connection error to {service_type} service at {endpoint}"
        logger.error(error_msg)
        raise InterServiceCommunicationError(error_msg)
    except requests.exceptions.RequestException as e:
        error_msg = f"Request error to {service_type} service: {str(e)}"
        logger.error(error_msg)
        raise InterServiceCommunicationError(error_msg)
    except ValueError as e:
        error_msg = f"Invalid JSON response from {service_type} service: {str(e)}"
        logger.error(error_msg)
        raise InterServiceCommunicationError(error_msg)


def verify_staff_permission(staff, required_role=None):
    """
    Verify if staff has permission to perform inventory import
    
    Args:
        staff: Staff instance
        required_role: Optional specific role required
        
    Returns:
        tuple: (is_authorized: bool, message: str)
    """
    if not staff.is_active:
        return False, "Staff account is not active"
    
    allowed_roles = ['warehouse_manager', 'warehouse_staff']
    
    if staff.role not in allowed_roles:
        return False, f"Staff role '{staff.role}' does not have permission for inventory import"
    
    if required_role and staff.role != required_role:
        return False, f"This operation requires '{required_role}' role"
    
    return True, "Staff has permission"
