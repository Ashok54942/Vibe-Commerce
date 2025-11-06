import requests
import sys
import json
from datetime import datetime

class ECommerceAPITester:
    def __init__(self, base_url="https://mock-shop-cart.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []
        self.cart_item_id = None

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            "test": name,
            "success": success,
            "details": details
        })

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)

            success = response.status_code == expected_status
            
            if success:
                print(f"   Status: {response.status_code} ✅")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)[:200]}...")
                    self.log_test(name, True)
                    return True, response_data
                except:
                    print(f"   Response: {response.text[:200]}...")
                    self.log_test(name, True)
                    return True, {}
            else:
                error_msg = f"Expected {expected_status}, got {response.status_code}"
                print(f"   Status: {response.status_code} ❌")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                    error_msg += f" - {error_data}"
                except:
                    print(f"   Error: {response.text}")
                    error_msg += f" - {response.text}"
                
                self.log_test(name, False, error_msg)
                return False, {}

        except Exception as e:
            error_msg = f"Request failed: {str(e)}"
            print(f"   Exception: {error_msg}")
            self.log_test(name, False, error_msg)
            return False, {}

    def test_get_products(self):
        """Test GET /api/products - Should return 8 mock products"""
        success, response = self.run_test(
            "GET Products",
            "GET",
            "products",
            200
        )
        
        if success and isinstance(response, list):
            if len(response) == 8:
                print(f"   ✅ Correct number of products: {len(response)}")
                # Check if products have required fields
                required_fields = ['id', 'name', 'description', 'price', 'image', 'category', 'stock']
                first_product = response[0]
                missing_fields = [field for field in required_fields if field not in first_product]
                if not missing_fields:
                    print(f"   ✅ Products have all required fields")
                    return True
                else:
                    print(f"   ❌ Products missing fields: {missing_fields}")
                    return False
            else:
                print(f"   ❌ Expected 8 products, got {len(response)}")
                return False
        return success

    def test_add_to_cart(self):
        """Test POST /api/cart - Add product to cart"""
        test_data = {
            "productId": "prod-1",
            "quantity": 2
        }
        
        success, response = self.run_test(
            "Add to Cart",
            "POST",
            "cart",
            200,
            data=test_data
        )
        
        if success and 'id' in response:
            self.cart_item_id = response['id']
            print(f"   ✅ Cart item created with ID: {self.cart_item_id}")
            
            # Verify the response has correct data
            if (response.get('productId') == 'prod-1' and 
                response.get('quantity') == 2 and
                'name' in response and 'price' in response):
                print(f"   ✅ Cart item has correct data")
                return True
            else:
                print(f"   ❌ Cart item data incorrect: {response}")
                return False
        return success

    def test_get_cart(self):
        """Test GET /api/cart - Get cart items with total"""
        success, response = self.run_test(
            "Get Cart",
            "GET",
            "cart",
            200
        )
        
        if success:
            required_fields = ['items', 'total', 'itemCount']
            missing_fields = [field for field in required_fields if field not in response]
            if not missing_fields:
                print(f"   ✅ Cart response has all required fields")
                print(f"   Items: {response.get('itemCount', 0)}, Total: ${response.get('total', 0)}")
                return True
            else:
                print(f"   ❌ Cart response missing fields: {missing_fields}")
                return False
        return success

    def test_update_cart_item(self):
        """Test PUT /api/cart/:id - Update item quantity"""
        if not self.cart_item_id:
            print("   ⚠️  No cart item ID available, skipping update test")
            self.log_test("Update Cart Item", False, "No cart item ID available")
            return False
        
        test_data = {"quantity": 3}
        
        success, response = self.run_test(
            "Update Cart Item",
            "PUT",
            f"cart/{self.cart_item_id}",
            200,
            data=test_data
        )
        
        if success and response.get('quantity') == 3:
            print(f"   ✅ Cart item quantity updated to 3")
            return True
        elif success:
            print(f"   ❌ Quantity not updated correctly: {response.get('quantity')}")
            return False
        return success

    def test_checkout(self):
        """Test POST /api/checkout - Process checkout"""
        # First get current cart items
        cart_success, cart_data = self.run_test(
            "Get Cart for Checkout",
            "GET",
            "cart",
            200
        )
        
        if not cart_success or not cart_data.get('items'):
            print("   ⚠️  No items in cart for checkout test")
            self.log_test("Checkout", False, "No items in cart")
            return False
        
        test_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "cartItems": cart_data['items']
        }
        
        success, response = self.run_test(
            "Checkout",
            "POST",
            "checkout",
            200,
            data=test_data
        )
        
        if success:
            required_fields = ['orderId', 'customerName', 'customerEmail', 'items', 'total', 'timestamp']
            missing_fields = [field for field in required_fields if field not in response]
            if not missing_fields:
                print(f"   ✅ Checkout receipt has all required fields")
                print(f"   Order ID: {response.get('orderId')}")
                print(f"   Total: ${response.get('total')}")
                return True
            else:
                print(f"   ❌ Checkout receipt missing fields: {missing_fields}")
                return False
        return success

    def test_remove_from_cart(self):
        """Test DELETE /api/cart/:id - Remove item from cart"""
        if not self.cart_item_id:
            print("   ⚠️  No cart item ID available, skipping remove test")
            self.log_test("Remove from Cart", False, "No cart item ID available")
            return False
        
        success, response = self.run_test(
            "Remove from Cart",
            "DELETE",
            f"cart/{self.cart_item_id}",
            200
        )
        
        if success and response.get('message'):
            print(f"   ✅ Item removed successfully")
            return True
        return success

    def test_cart_empty_after_checkout(self):
        """Verify cart is empty after checkout"""
        success, response = self.run_test(
            "Verify Cart Empty After Checkout",
            "GET",
            "cart",
            200
        )
        
        if success and response.get('itemCount') == 0:
            print(f"   ✅ Cart is empty after checkout")
            return True
        elif success:
            print(f"   ❌ Cart still has items after checkout: {response.get('itemCount')}")
            return False
        return success

    def run_all_tests(self):
        """Run all API tests in sequence"""
        print("🚀 Starting E-Commerce API Tests")
        print(f"Base URL: {self.base_url}")
        print("=" * 60)

        # Test sequence
        tests = [
            ("Products API", self.test_get_products),
            ("Add to Cart API", self.test_add_to_cart),
            ("Get Cart API", self.test_get_cart),
            ("Update Cart Item API", self.test_update_cart_item),
            ("Checkout API", self.test_checkout),
            ("Cart Empty After Checkout", self.test_cart_empty_after_checkout),
        ]

        for test_name, test_func in tests:
            print(f"\n📋 Running {test_name}...")
            try:
                test_func()
            except Exception as e:
                print(f"❌ {test_name} failed with exception: {str(e)}")
                self.log_test(test_name, False, f"Exception: {str(e)}")

        # Final results
        print("\n" + "=" * 60)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
            return 0
        else:
            print("⚠️  Some tests failed. Check the details above.")
            return 1

def main():
    tester = ECommerceAPITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())