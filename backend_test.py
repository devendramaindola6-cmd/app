import requests
import sys
import json
from datetime import datetime, timedelta

class MasterclassAPITester:
    def __init__(self, base_url="https://masterclass-hub-2.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.created_masterclass_ids = []

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if isinstance(response_data, list):
                        print(f"   Response: {len(response_data)} items returned")
                    elif isinstance(response_data, dict):
                        if 'id' in response_data:
                            print(f"   Response: ID {response_data['id']}")
                        else:
                            print(f"   Response: {response_data}")
                except:
                    print(f"   Response: {response.text[:100]}...")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")

            return success, response.json() if response.text else {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root API", "GET", "", 200)

    def test_get_upcoming_masterclasses(self):
        """Test getting upcoming masterclasses"""
        success, response = self.run_test("Get Upcoming Masterclasses", "GET", "masterclasses", 200)
        if success:
            print(f"   Found {len(response)} upcoming masterclasses")
            # Verify date filtering - all should be future dates
            today = datetime.now().date().isoformat()
            for mc in response:
                if mc['date'] < today:
                    print(f"   ⚠️  Warning: Found past date {mc['date']} in upcoming masterclasses")
        return success, response

    def test_get_past_masterclasses(self):
        """Test getting past masterclasses"""
        success, response = self.run_test("Get Past Masterclasses", "GET", "masterclasses/past", 200)
        if success:
            print(f"   Found {len(response)} past masterclasses")
            # Verify date filtering - all should be past dates with recordings
            today = datetime.now().date().isoformat()
            for mc in response:
                if mc['date'] >= today:
                    print(f"   ⚠️  Warning: Found future date {mc['date']} in past masterclasses")
                if not mc.get('recording_url'):
                    print(f"   ⚠️  Warning: Past masterclass {mc['id']} has no recording URL")
        return success, response

    def test_create_masterclass(self, title, date_offset_days=7):
        """Create a test masterclass"""
        future_date = (datetime.now() + timedelta(days=date_offset_days)).date().isoformat()
        
        masterclass_data = {
            "title": title,
            "description": f"Test description for {title}",
            "instructor": "Test Instructor",
            "date": future_date,
            "time": "3:00 PM EST",
            "duration": "90 mins",
            "image_url": "https://example.com/image.jpg",
            "recording_url": None if date_offset_days > 0 else "https://example.com/recording.mp4"
        }
        
        success, response = self.run_test(
            f"Create Masterclass ({title})",
            "POST",
            "admin/masterclass",
            200,
            data=masterclass_data
        )
        
        if success and 'id' in response:
            self.created_masterclass_ids.append(response['id'])
            return response['id']
        return None

    def test_get_all_masterclasses_admin(self):
        """Test admin endpoint to get all masterclasses"""
        return self.run_test("Get All Masterclasses (Admin)", "GET", "admin/masterclasses", 200)

    def test_update_masterclass(self, masterclass_id):
        """Test updating a masterclass"""
        update_data = {
            "title": "Updated Test Masterclass",
            "description": "Updated description",
            "duration": "120 mins"
        }
        
        return self.run_test(
            "Update Masterclass",
            "PUT",
            f"admin/masterclass/{masterclass_id}",
            200,
            data=update_data
        )

    def test_delete_masterclass(self, masterclass_id):
        """Test deleting a masterclass"""
        success, response = self.run_test(
            "Delete Masterclass",
            "DELETE",
            f"admin/masterclass/{masterclass_id}",
            200
        )
        
        if success and masterclass_id in self.created_masterclass_ids:
            self.created_masterclass_ids.remove(masterclass_id)
        
        return success, response

    def test_register_for_masterclass(self, masterclass_id, email_suffix=""):
        """Test registering for a masterclass"""
        registration_data = {
            "name": "Test User",
            "email": f"test{email_suffix}@example.com",
            "contact": "+1234567890",
            "masterclass_id": masterclass_id
        }
        
        return self.run_test(
            "Register for Masterclass",
            "POST",
            "register",
            200,
            data=registration_data
        )

    def test_duplicate_registration(self, masterclass_id):
        """Test duplicate registration prevention"""
        registration_data = {
            "name": "Test User",
            "email": "test@example.com",  # Same email as previous test
            "contact": "+1234567890",
            "masterclass_id": masterclass_id
        }
        
        return self.run_test(
            "Duplicate Registration (Should Fail)",
            "POST",
            "register",
            400,  # Should return 400 for duplicate
            data=registration_data
        )

    def test_register_nonexistent_masterclass(self):
        """Test registering for non-existent masterclass"""
        registration_data = {
            "name": "Test User",
            "email": "test2@example.com",
            "contact": "+1234567890",
            "masterclass_id": "nonexistent-id"
        }
        
        return self.run_test(
            "Register for Non-existent Masterclass",
            "POST",
            "register",
            404,  # Should return 404
            data=registration_data
        )

    def test_get_all_registrations(self):
        """Test getting all registrations (admin)"""
        return self.run_test("Get All Registrations", "GET", "admin/registrations", 200)

    def cleanup(self):
        """Clean up created test data"""
        print(f"\n🧹 Cleaning up {len(self.created_masterclass_ids)} test masterclasses...")
        for mc_id in self.created_masterclass_ids.copy():
            self.test_delete_masterclass(mc_id)

def main():
    print("🚀 Starting Masterclass API Tests")
    print("=" * 50)
    
    tester = MasterclassAPITester()
    
    try:
        # Test basic endpoints
        tester.test_root_endpoint()
        
        # Test public endpoints
        tester.test_get_upcoming_masterclasses()
        tester.test_get_past_masterclasses()
        
        # Test admin CRUD operations
        print("\n📝 Testing Admin CRUD Operations")
        
        # Create test masterclasses
        future_mc_id = tester.test_create_masterclass("Future Test Masterclass", 7)
        past_mc_id = tester.test_create_masterclass("Past Test Masterclass", -7)
        
        if future_mc_id:
            # Test admin view
            tester.test_get_all_masterclasses_admin()
            
            # Test update
            tester.test_update_masterclass(future_mc_id)
            
            # Test registration flow
            print("\n👥 Testing Registration Flow")
            tester.test_register_for_masterclass(future_mc_id)
            tester.test_duplicate_registration(future_mc_id)
            tester.test_register_nonexistent_masterclass()
            
            # Test registrations view
            tester.test_get_all_registrations()
        
        # Test date filtering after creating test data
        print("\n📅 Re-testing Date Filtering")
        tester.test_get_upcoming_masterclasses()
        tester.test_get_past_masterclasses()
        
    except Exception as e:
        print(f"\n💥 Test suite failed with error: {str(e)}")
    
    finally:
        # Cleanup
        tester.cleanup()
    
    # Print results
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} passed")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        return 0
    else:
        print(f"❌ {tester.tests_run - tester.tests_passed} tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())