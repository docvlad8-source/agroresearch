import requests
import sys
import json
from datetime import datetime

class AgroResearchAPITester:
    def __init__(self, base_url="https://crop-market-intel.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def run_test(self, name, method, endpoint, expected_status, data=None, timeout=30):
        """Run a single API test"""
        url = f"{self.base_url}{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=timeout)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=timeout)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response keys: {list(response_data.keys()) if isinstance(response_data, dict) else 'Non-dict response'}")
                except:
                    print(f"   Response: {response.text[:100]}...")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
                self.failed_tests.append({
                    'name': name,
                    'endpoint': endpoint,
                    'expected': expected_status,
                    'actual': response.status_code,
                    'response': response.text[:200]
                })

            return success, response.json() if success and response.text else {}

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Timeout after {timeout}s")
            self.failed_tests.append({
                'name': name,
                'endpoint': endpoint,
                'error': f'Timeout after {timeout}s'
            })
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.failed_tests.append({
                'name': name,
                'endpoint': endpoint,
                'error': str(e)
            })
            return False, {}

    def test_root_endpoint(self):
        """Test GET /api/ - базовый endpoint"""
        success, response = self.run_test(
            "Root Endpoint",
            "GET",
            "/",
            200
        )
        return success

    def test_sources_endpoint(self):
        """Test GET /api/sources - список источников данных"""
        success, response = self.run_test(
            "Sources Endpoint",
            "GET",
            "/sources",
            200
        )
        if success:
            sources = response.get('sources', [])
            expected_sources = ['fao', 'worldbank', 'imf', 'oecd']
            found_sources = [s.get('id') for s in sources]
            print(f"   Found sources: {found_sources}")
            if all(src in found_sources for src in expected_sources):
                print(f"   ✅ All expected sources present")
            else:
                print(f"   ⚠️  Missing sources: {set(expected_sources) - set(found_sources)}")
        return success

    def test_countries_endpoint(self):
        """Test GET /api/countries - список стран и регионов"""
        success, response = self.run_test(
            "Countries Endpoint",
            "GET",
            "/countries",
            200
        )
        if success:
            countries = response.get('countries', [])
            regions = response.get('regions', {})
            print(f"   Found {len(countries)} countries in {len(regions)} regions")
            expected_regions = ['ЕАЭС', 'ЕС', 'OECD', 'Другие']
            found_regions = list(regions.keys())
            if all(region in found_regions for region in expected_regions):
                print(f"   ✅ All expected regions present")
            else:
                print(f"   ⚠️  Missing regions: {set(expected_regions) - set(found_regions)}")
        return success

    def test_products_endpoint(self):
        """Test GET /api/products - список аграрных продуктов"""
        success, response = self.run_test(
            "Products Endpoint",
            "GET",
            "/products",
            200
        )
        if success:
            products = response.get('products', [])
            categories = response.get('categories', {})
            print(f"   Found {len(products)} products in {len(categories)} categories")
            expected_categories = ['Зерновые', 'Масличные', 'Мясо', 'Молочные']
            found_categories = list(categories.keys())
            if any(cat in found_categories for cat in expected_categories):
                print(f"   ✅ Expected categories found")
            else:
                print(f"   ⚠️  No expected categories found")
        return success

    def test_search_endpoint(self):
        """Test POST /api/search - AI поиск с запросом"""
        test_query = {
            "query": "Производство пшеницы в России за 2023 год",
            "sources": ["fao", "worldbank"],
            "countries": ["russia"],
            "products": ["wheat"]
        }
        
        success, response = self.run_test(
            "Search Endpoint",
            "POST",
            "/search",
            200,
            data=test_query,
            timeout=60  # AI search might take longer
        )
        
        if success:
            required_fields = ['id', 'query', 'response', 'sources_used', 'timestamp']
            missing_fields = [field for field in required_fields if field not in response]
            if not missing_fields:
                print(f"   ✅ All required fields present")
                print(f"   Response length: {len(response.get('response', ''))}")
                print(f"   Sources used: {response.get('sources_used', [])}")
            else:
                print(f"   ⚠️  Missing fields: {missing_fields}")
        
        return success, response.get('id') if success else None

    def test_search_history_endpoint(self):
        """Test GET /api/search/history - история поиска"""
        success, response = self.run_test(
            "Search History Endpoint",
            "GET",
            "/search/history",
            200
        )
        if success:
            history = response.get('history', [])
            print(f"   Found {len(history)} history items")
            if history:
                first_item = history[0]
                required_fields = ['id', 'query', 'response_preview', 'timestamp', 'sources_used']
                missing_fields = [field for field in required_fields if field not in first_item]
                if not missing_fields:
                    print(f"   ✅ History item structure correct")
                else:
                    print(f"   ⚠️  Missing fields in history item: {missing_fields}")
        return success

    def test_search_result_by_id(self, search_id):
        """Test GET /api/search/history/{search_id}"""
        if not search_id:
            print("⏭️  Skipping search result by ID test - no search ID available")
            return True
            
        success, response = self.run_test(
            "Get Search Result by ID",
            "GET",
            f"/search/history/{search_id}",
            200
        )
        return success

    def test_simple_search(self):
        """Test simple search without filters"""
        simple_query = {
            "query": "Цены на зерно"
        }
        
        success, response = self.run_test(
            "Simple Search (no filters)",
            "POST",
            "/search",
            200,
            data=simple_query,
            timeout=60
        )
        return success

def main():
    print("🌾 AgroResearch API Testing Suite")
    print("=" * 50)
    
    # Setup
    tester = AgroResearchAPITester()
    search_id = None

    # Run tests in order
    print("\n📋 Running Backend API Tests...")
    
    # Basic endpoints
    tester.test_root_endpoint()
    tester.test_sources_endpoint()
    tester.test_countries_endpoint()
    tester.test_products_endpoint()
    
    # Search functionality
    success, search_id = tester.test_search_endpoint()
    tester.test_simple_search()
    
    # History endpoints
    tester.test_search_history_endpoint()
    tester.test_search_result_by_id(search_id)

    # Print results
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} passed")
    
    if tester.failed_tests:
        print("\n❌ Failed Tests:")
        for test in tester.failed_tests:
            error_msg = test.get('error', f"Expected {test.get('expected')}, got {test.get('actual')}")
            print(f"   - {test['name']}: {error_msg}")
    
    success_rate = (tester.tests_passed / tester.tests_run) * 100 if tester.tests_run > 0 else 0
    print(f"\n🎯 Success Rate: {success_rate:.1f}%")
    
    if success_rate >= 80:
        print("✅ Backend API tests mostly successful!")
        return 0
    else:
        print("❌ Backend API has significant issues")
        return 1

if __name__ == "__main__":
    sys.exit(main())