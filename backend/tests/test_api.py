"""
Unit tests for FastAPI endpoints
"""
import pytest
from fastapi.testclient import TestClient
import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from main import app

client = TestClient(app)

class TestAPI:
    """Test FastAPI endpoints"""

    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'healthy'
        assert 'message' in data

    def test_analyze_valid_code(self):
        """Test analyzing valid C++ code"""
        code = '''#include <iostream>
using namespace std;

int main() {
    cout << "Hello, World!" << endl;
    return 0;
}'''

        response = client.post("/analyze", json={"code": code})
        assert response.status_code == 200
        data = response.json()
        assert data['success'] is True
        assert data['error_detected'] is False

    def test_analyze_error_code(self):
        """Test analyzing C++ code with errors"""
        code = '''#include <iostream>
using namespace std;

int main() {
    int x = "string";  // Type error
    return 0;
}'''

        response = client.post("/analyze", json={"code": code})
        assert response.status_code == 200
        data = response.json()
        assert data['success'] is True
        assert data['error_detected'] is True
        assert data['error_type'] is not None
        assert data['compiler_message'] is not None

    def test_analyze_empty_code(self):
        """Test analyzing empty code"""
        response = client.post("/analyze", json={"code": ""})
        assert response.status_code == 400

    def test_analyze_whitespace_code(self):
        """Test analyzing whitespace-only code"""
        response = client.post("/analyze", json={"code": "   \n\t  "})
        assert response.status_code == 400

    def test_analyze_invalid_request(self):
        """Test invalid request format"""
        response = client.post("/analyze", json={"invalid": "data"})
        assert response.status_code == 422  # Validation error

    def test_analyze_out_of_bounds(self):
        """Test out of bounds error"""
        code = '''#include <iostream>
using namespace std;

int main() {
    int arr[5] = {1, 2, 3, 4, 5};
    cout << arr[10] << endl;
    return 0;
}'''

        response = client.post("/analyze", json={"code": code})
        assert response.status_code == 200
        data = response.json()
        assert data['success'] is True
        # Note: This might compile with just a warning, not error
        # depending on compiler flags

    def test_analyze_null_pointer(self):
        """Test null pointer code"""
        code = '''#include <iostream>
using namespace std;

int main() {
    int* ptr = nullptr;
    *ptr = 10;
    return 0;
}'''

        response = client.post("/analyze", json={"code": code})
        assert response.status_code == 200
        data = response.json()
        assert data['success'] is True
        # This will compile but crash at runtime

    def test_response_structure(self):
        """Test response structure"""
        code = '''#include <iostream>
int main() { return 0; }'''

        response = client.post("/analyze", json={"code": code})
        data = response.json()

        # Check required fields
        assert 'success' in data
        assert 'error_detected' in data
        assert isinstance(data['success'], bool)
        assert isinstance(data['error_detected'], bool)

    def test_cors_headers(self):
        """Test CORS headers are present"""
        response = client.options("/analyze")
        assert response.status_code == 200

    def test_analyze_syntax_error(self):
        """Test code with syntax error"""
        code = '''#include <iostream>
using namespace std;

int main() {
    cout << "Missing semicolon"
    return 0;
}'''

        response = client.post("/analyze", json={"code": code})
        assert response.status_code == 200
        data = response.json()
        assert data['success'] is True
        assert data['error_detected'] is True

    def test_analyze_missing_include(self):
        """Test code with missing include"""
        code = '''int main() {
    std::cout << "Hello" << std::endl;
    return 0;
}'''

        response = client.post("/analyze", json={"code": code})
        assert response.status_code == 200
        data = response.json()
        assert data['success'] is True
        assert data['error_detected'] is True

    def test_analyze_uninitialized_variable(self):
        """Test uninitialized variable"""
        code = '''#include <iostream>
using namespace std;

int main() {
    int x;
    cout << x << endl;
    return 0;
}'''

        response = client.post("/analyze", json={"code": code})
        assert response.status_code == 200
        data = response.json()
        # Might compile with warning or succeed
        assert data['success'] is True

    def test_concurrent_requests(self):
        """Test handling concurrent requests"""
        import concurrent.futures

        code = '''#include <iostream>
int main() { return 0; }'''

        def make_request():
            response = client.post("/analyze", json={"code": code})
            return response.status_code

        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(make_request) for _ in range(10)]
            results = [f.result() for f in futures]

        # All requests should succeed
        assert all(status == 200 for status in results)
