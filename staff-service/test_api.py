"""
Staff Service - API Testing Examples
Test the inventory import functionality and inter-service communication
"""

import requests
import json

# Base URL for Staff Service
STAFF_SERVICE_URL = "http://localhost:8000"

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


def test_create_staff():
    """Test: Create a new staff member"""
    print(f"\n{YELLOW}[TEST 1] Creating Staff Member{RESET}")
    
    payload = {
        "username": "staff_manager_001",
        "email": "manager@warehouse.local",
        "full_name": "Nguyễn Văn Manager",
        "role": "warehouse_manager",
        "is_active": True
    }
    
    response = requests.post(
        f"{STAFF_SERVICE_URL}/api/staff/",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print_response("Create Staff Response", response, response.status_code == 201)
    
    if response.status_code == 201:
        return response.json()['id']
    return None


def test_create_warehouse_staff():
    """Test: Create warehouse staff"""
    print(f"\n{YELLOW}[TEST 2] Creating Warehouse Staff{RESET}")
    
    payload = {
        "username": "warehouse_staff_001",
        "email": "staff@warehouse.local",
        "full_name": "Trần Văn Kỹ",
        "role": "warehouse_staff",
        "is_active": True
    }
    
    response = requests.post(
        f"{STAFF_SERVICE_URL}/api/staff/",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print_response("Create Warehouse Staff Response", response, response.status_code == 201)
    
    if response.status_code == 201:
        return response.json()['id']
    return None


def test_list_staff():
    """Test: List all staff members"""
    print(f"\n{YELLOW}[TEST 3] Listing Staff Members{RESET}")
    
    response = requests.get(f"{STAFF_SERVICE_URL}/api/staff/")
    
    print_response("List Staff Response", response, response.status_code == 200)
    return response.json()


def test_import_inventory_laptop(staff_id):
    """Test: Import inventory for Laptop Service"""
    print(f"\n{YELLOW}[TEST 4] Importing Laptop Inventory{RESET}")
    
    payload = {
        "staff_id": staff_id,
        "service_type": "laptop",
        "product_id": 1,
        "product_name": "Dell XPS 13",
        "quantity": 10,
        "notes": "New shipment from supplier ABC"
    }
    
    response = requests.post(
        f"{STAFF_SERVICE_URL}/api/import/",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    is_success = response.status_code in [200, 424]  # 200=success, 424=service unavailable
    print_response("Laptop Import Response", response, is_success)
    
    if response.status_code == 200:
        return response.json()['import_log']['id']
    return None


def test_import_inventory_mobile(staff_id):
    """Test: Import inventory for Mobile Service"""
    print(f"\n{YELLOW}[TEST 5] Importing Mobile Inventory{RESET}")
    
    payload = {
        "staff_id": staff_id,
        "service_type": "mobile",
        "product_id": 1,
        "product_name": "iPhone 15 Pro",
        "quantity": 25,
        "notes": "September stock replenishment"
    }
    
    response = requests.post(
        f"{STAFF_SERVICE_URL}/api/import/",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    is_success = response.status_code in [200, 424]
    print_response("Mobile Import Response", response, is_success)
    
    return response.json() if response.status_code == 200 else None


def test_import_with_invalid_staff():
    """Test: Try to import with non-existent staff"""
    print(f"\n{YELLOW}[TEST 6] Testing Invalid Staff ID{RESET}")
    
    payload = {
        "staff_id": 9999,  # Non-existent
        "service_type": "laptop",
        "product_id": 1,
        "product_name": "Test Product",
        "quantity": 5
    }
    
    response = requests.post(
        f"{STAFF_SERVICE_URL}/api/import/",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print_response("Invalid Staff Response", response, response.status_code == 404)


def test_import_with_invalid_data():
    """Test: Try to import with invalid data"""
    print(f"\n{YELLOW}[TEST 7] Testing Invalid Data{RESET}")
    
    payload = {
        "staff_id": 1,
        "service_type": "invalid_service",  # Invalid
        "product_id": 1,
        "product_name": "Test",
        "quantity": -5  # Negative quantity
    }
    
    response = requests.post(
        f"{STAFF_SERVICE_URL}/api/import/",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print_response("Invalid Data Response", response, response.status_code == 400)


def test_list_import_logs():
    """Test: List all import logs"""
    print(f"\n{YELLOW}[TEST 8] Listing Import Logs{RESET}")
    
    response = requests.get(f"{STAFF_SERVICE_URL}/api/import-logs/")
    
    print_response("Import Logs Response", response, response.status_code == 200)
    
    if response.status_code == 200 and response.json():
        return response.json()[0]['staff'] if len(response.json()) > 0 else None
    return None


def test_staff_import_history(staff_id):
    """Test: Get import history for specific staff"""
    print(f"\n{YELLOW}[TEST 9] Listing Staff Import History{RESET}")
    
    response = requests.get(f"{STAFF_SERVICE_URL}/api/staff/{staff_id}/import-logs/")
    
    print_response("Staff Import History Response", response, response.status_code == 200)


def test_permission_denied_checker():
    """Test: Checker role should not be able to import"""
    print(f"\n{YELLOW}[TEST 10] Testing Permission Denied (Checker Role){RESET}")
    
    # First create a checker
    staff_payload = {
        "username": "checker_001",
        "email": "checker@warehouse.local",
        "full_name": "Lê Văn Checker",
        "role": "checker",
        "is_active": True
    }
    
    create_response = requests.post(
        f"{STAFF_SERVICE_URL}/api/staff/",
        json=staff_payload,
        headers={"Content-Type": "application/json"}
    )
    
    if create_response.status_code == 201:
        checker_id = create_response.json()['id']
        
        # Try to import with checker
        import_payload = {
            "staff_id": checker_id,
            "service_type": "laptop",
            "product_id": 1,
            "product_name": "Test",
            "quantity": 5
        }
        
        response = requests.post(
            f"{STAFF_SERVICE_URL}/api/import/",
            json=import_payload,
            headers={"Content-Type": "application/json"}
        )
        
        print_response("Permission Denied Response", response, response.status_code == 403)
    else:
        print("Failed to create checker for testing")


def run_all_tests():
    """Run all test cases"""
    print(f"\n{GREEN}╔════════════════════════════════════════════════════════════╗")
    print(f"║        Staff Service - Integration Test Suite               ║")
    print(f"╚════════════════════════════════════════════════════════════╝{RESET}")
    
    try:
        # Basic tests
        manager_id = test_create_staff()
        staff_id = test_create_warehouse_staff()
        test_list_staff()
        
        # Import tests (if staff was created)
        if manager_id:
            test_import_inventory_laptop(manager_id)
            test_import_inventory_mobile(manager_id)
        
        # Error handling tests
        test_import_with_invalid_staff()
        test_import_with_invalid_data()
        test_permission_denied_checker()
        
        # Query tests
        test_list_import_logs()
        if manager_id:
            test_staff_import_history(manager_id)
        
        print(f"\n{GREEN}{'='*60}")
        print(f"All tests completed!")
        print(f"{'='*60}{RESET}")
        
    except requests.exceptions.ConnectionError:
        print(f"\n{RED}ERROR: Cannot connect to Staff Service at {STAFF_SERVICE_URL}")
        print(f"Make sure the service is running on port 8000{RESET}")
    except Exception as e:
        print(f"\n{RED}ERROR: {str(e)}{RESET}")


if __name__ == "__main__":
    run_all_tests()
