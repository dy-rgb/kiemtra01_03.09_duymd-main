"""
Customer Service - Complete API Testing Examples
Test registration, authentication, product search, and inter-service communication
"""

import requests
import json

# Base URL for Customer Service
CUSTOMER_SERVICE_URL = "http://localhost:8000"

# Colors for console output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
RESET = '\033[0m'


def print_response(title, response, is_success=True):
    """Pretty print API response"""
    color = GREEN if is_success else RED
    print(f"\n{color}{'='*60}")
    print(f"{title}")
    print(f"{'='*60}{RESET}")
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response:\n{json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response:\n{response.text}")


def test_register_customer():
    """Test: Register a new customer account"""
    print(f"\n{YELLOW}[TEST 1] Customer Registration (with auto cart init){RESET}")
    
    payload = {
        "username": "customer001",
        "email": "customer@example.com",
        "password": "SecurePassword123",
        "password_confirm": "SecurePassword123",
        "first_name": "Nguyễn",
        "last_name": "Văn A",
        "phone": "0901234567",
        "address": "123 Main Street",
        "city": "Hà Nội",
        "country": "Vietnam",
        "postal_code": "100000"
    }
    
    response = requests.post(
        f"{CUSTOMER_SERVICE_URL}/api/auth/register/",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print_response("Registration Response", response, response.status_code == 201)
    
    if response.status_code == 201:
        data = response.json()
        return {
            'customer_id': data['customer']['id'],
            'username': data['customer']['username'],
            'access_token': data['tokens']['access'],
            'refresh_token': data['tokens']['refresh'],
            'cart_initialized': data.get('cart_initialized')
        }
    return None


def test_register_duplicate_email():
    """Test: Try to register with duplicate email"""
    print(f"\n{YELLOW}[TEST 2] Duplicate Email Registration{RESET}")
    
    payload = {
        "username": "customer002",
        "email": "customer@example.com",  # Same email as test 1
        "password": "Password123",
        "password_confirm": "Password123",
        "first_name": "Test",
        "last_name": "User",
    }
    
    response = requests.post(
        f"{CUSTOMER_SERVICE_URL}/api/auth/register/",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print_response("Duplicate Email Response", response, response.status_code == 400)


def test_invalid_password_confirmation():
    """Test: Register with mismatched passwords"""
    print(f"\n{YELLOW}[TEST 3] Invalid Password Confirmation{RESET}")
    
    payload = {
        "username": "customer003",
        "email": "customer3@example.com",
        "password": "SecurePassword123",
        "password_confirm": "DifferentPassword",  # Mismatch
        "first_name": "Test",
        "last_name": "User",
    }
    
    response = requests.post(
        f"{CUSTOMER_SERVICE_URL}/api/auth/register/",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print_response("Password Mismatch Response", response, response.status_code == 400)


def test_login(username, password):
    """Test: Login and get JWT tokens"""
    print(f"\n{YELLOW}[TEST 4] Customer Login (JWT Authentication){RESET}")
    
    payload = {
        "username": username,
        "password": password
    }
    
    response = requests.post(
        f"{CUSTOMER_SERVICE_URL}/api/auth/login/",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print_response("Login Response", response, response.status_code == 200)
    
    if response.status_code == 200:
        data = response.json()
        return {
            'access_token': data['tokens']['access'],
            'refresh_token': data['tokens']['refresh']
        }
    return None


def test_invalid_credentials():
    """Test: Login with invalid credentials"""
    print(f"\n{YELLOW}[TEST 5] Invalid Credentials Login{RESET}")
    
    payload = {
        "username": "customer001",
        "password": "WrongPassword"
    }
    
    response = requests.post(
        f"{CUSTOMER_SERVICE_URL}/api/auth/login/",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print_response("Invalid Credentials Response", response, response.status_code == 401)


def test_get_profile(access_token):
    """Test: Get customer profile"""
    print(f"\n{YELLOW}[TEST 6] Get Customer Profile{RESET}")
    
    response = requests.get(
        f"{CUSTOMER_SERVICE_URL}/api/profile/",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    
    print_response("Get Profile Response", response, response.status_code == 200)


def test_update_profile(access_token):
    """Test: Update customer profile"""
    print(f"\n{YELLOW}[TEST 7] Update Customer Profile{RESET}")
    
    payload = {
        "phone": "0987654321",
        "address": "456 New Street",
        "city": "Hồ Chí Minh",
        "country": "Vietnam"
    }
    
    response = requests.put(
        f"{CUSTOMER_SERVICE_URL}/api/profile/",
        json=payload,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
    )
    
    print_response("Update Profile Response", response, response.status_code == 200)


def test_search_all_products(access_token):
    """Test: Search products from both services"""
    print(f"\n{YELLOW}[TEST 8] Search Products (All Services){RESET}")
    
    response = requests.get(
        f"{CUSTOMER_SERVICE_URL}/api/search/?q=Dell",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    
    print_response("Search All Products Response", response, response.status_code == 200)


def test_search_laptop_only(access_token):
    """Test: Search only Laptop products"""
    print(f"\n{YELLOW}[TEST 9] Search Laptops Only{RESET}")
    
    response = requests.get(
        f"{CUSTOMER_SERVICE_URL}/api/search/?q=Intel&service_type=laptop",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    
    print_response("Search Laptops Response", response, response.status_code == 200)


def test_search_mobile_only(access_token):
    """Test: Search only Mobile products"""
    print(f"\n{YELLOW}[TEST 10] Search Mobiles Only{RESET}")
    
    response = requests.get(
        f"{CUSTOMER_SERVICE_URL}/api/search/?q=iPhone&service_type=mobile",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    
    print_response("Search Mobiles Response", response, response.status_code == 200)


def test_search_short_query(access_token):
    """Test: Search with query too short"""
    print(f"\n{YELLOW}[TEST 11] Search Query Too Short{RESET}")
    
    response = requests.get(
        f"{CUSTOMER_SERVICE_URL}/api/search/?q=a",  # Less than 2 chars
        headers={"Authorization": f"Bearer {access_token}"}
    )
    
    print_response("Short Query Error Response", response, response.status_code == 400)


def test_product_details(access_token):
    """Test: Get product details"""
    print(f"\n{YELLOW}[TEST 12] Get Product Details{RESET}")
    
    response = requests.get(
        f"{CUSTOMER_SERVICE_URL}/api/product-details/?service_type=laptop&product_id=1",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    
    # May fail if product doesn't exist, but tests the endpoint
    print_response(
        "Product Details Response", 
        response, 
        response.status_code in [200, 424]
    )


def test_search_history(access_token):
    """Test: View search history"""
    print(f"\n{YELLOW}[TEST 13] View Search History{RESET}")
    
    response = requests.get(
        f"{CUSTOMER_SERVICE_URL}/api/search-history/?limit=10",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    
    print_response("Search History Response", response, response.status_code == 200)


def test_unauthorized_access():
    """Test: Access protected endpoint without token"""
    print(f"\n{YELLOW}[TEST 14] Unauthorized Access (No Token){RESET}")
    
    response = requests.get(f"{CUSTOMER_SERVICE_URL}/api/profile/")
    
    print_response("Unauthorized Response", response, response.status_code == 401)


def test_refresh_token(refresh_token):
    """Test: Refresh JWT access token"""
    print(f"\n{YELLOW}[TEST 15] Refresh JWT Token{RESET}")
    
    payload = {
        "refresh": refresh_token
    }
    
    response = requests.post(
        f"{CUSTOMER_SERVICE_URL}/api/auth/refresh/",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print_response("Refresh Token Response", response, response.status_code == 200)
    
    if response.status_code == 200:
        return response.json()['access']
    return None


def run_all_tests():
    """Run all test cases"""
    print(f"\n{GREEN}╔════════════════════════════════════════════════════════════╗")
    print(f"║     Customer Service - Complete Integration Test Suite     ║")
    print(f"╚════════════════════════════════════════════════════════════╝{RESET}")
    
    try:
        # Registration tests
        customer_data = test_register_customer()
        test_register_duplicate_email()
        test_invalid_password_confirmation()
        
        # Authentication tests
        if customer_data:
            tokens = test_login(customer_data['username'], "SecurePassword123")
            test_invalid_credentials()
            
            if tokens:
                access_token = tokens['access_token']
                refresh_token = tokens['refresh_token']
                
                # Profile tests
                test_get_profile(access_token)
                test_update_profile(access_token)
                
                # Search tests
                test_search_all_products(access_token)
                test_search_laptop_only(access_token)
                test_search_mobile_only(access_token)
                test_search_short_query(access_token)
                test_product_details(access_token)
                test_search_history(access_token)
                
                # Token refresh test
                new_access_token = test_refresh_token(refresh_token)
        
        # Security tests
        test_unauthorized_access()
        
        print(f"\n{GREEN}{'='*60}")
        print(f"All tests completed!")
        print(f"{'='*60}{RESET}")
        
    except requests.exceptions.ConnectionError:
        print(f"\n{RED}ERROR: Cannot connect to Customer Service at {CUSTOMER_SERVICE_URL}")
        print(f"Make sure the service is running on port 8000{RESET}")
    except Exception as e:
        print(f"\n{RED}ERROR: {str(e)}{RESET}")


if __name__ == "__main__":
    run_all_tests()
