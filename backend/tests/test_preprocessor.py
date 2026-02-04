"""
Unit tests for preprocessor
"""
import pytest
import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from preprocessor import CppPreprocessor

class TestCppPreprocessor:
    """Test preprocessor functionality"""

    def test_initialization(self):
        """Test preprocessor initialization"""
        preprocessor = CppPreprocessor()
        assert preprocessor.compiler_path == 'g++'
        assert preprocessor.timeout == 10

    def test_initialization_custom_params(self):
        """Test preprocessor with custom parameters"""
        preprocessor = CppPreprocessor(compiler_path='gcc', timeout=20)
        assert preprocessor.compiler_path == 'gcc'
        assert preprocessor.timeout == 20

    def test_compile_valid_code(self):
        """Test compiling valid C++ code"""
        preprocessor = CppPreprocessor()
        code = '''#include <iostream>
using namespace std;

int main() {
    cout << "Hello, World!" << endl;
    return 0;
}'''

        success, stdout, stderr = preprocessor.compile_code(code)
        assert success is True

    def test_compile_invalid_code(self):
        """Test compiling invalid C++ code"""
        preprocessor = CppPreprocessor()
        code = '''#include <iostream>
using namespace std;

int main() {
    int x = "string";  // Type error
    return 0;
}'''

        success, stdout, stderr = preprocessor.compile_code(code)
        assert success is False
        assert len(stderr) > 0

    def test_extract_line_number(self):
        """Test extracting line number from error message"""
        preprocessor = CppPreprocessor()

        # GCC format
        error_msg = "test.cpp:5:10: error: invalid conversion"
        line_num = preprocessor.extract_line_number(error_msg)
        assert line_num == 5

        # Alternative format
        error_msg = "error at line 42"
        line_num = preprocessor.extract_line_number(error_msg)
        assert line_num == 42

        # No line number
        error_msg = "generic error message"
        line_num = preprocessor.extract_line_number(error_msg)
        assert line_num is None

    def test_extract_error_type_segfault(self):
        """Test detecting segmentation fault"""
        preprocessor = CppPreprocessor()
        error_msg = "Segmentation fault (core dumped)"
        error_type = preprocessor.extract_error_type(error_msg)
        assert error_type == "Segmentation Fault"

    def test_extract_error_type_out_of_bounds(self):
        """Test detecting out of bounds error"""
        preprocessor = CppPreprocessor()
        error_msg = "warning: array subscript 10 is above array bounds"
        error_type = preprocessor.extract_error_type(error_msg)
        assert error_type == "Out-of-Bounds Access"

    def test_extract_error_type_buffer_overflow(self):
        """Test detecting buffer overflow"""
        preprocessor = CppPreprocessor()
        error_msg = "warning: writing 27 bytes into a region of size 10"
        error_type = preprocessor.extract_error_type(error_msg)
        assert error_type == "Buffer Overflow"

    def test_extract_error_type_null_pointer(self):
        """Test detecting null pointer"""
        preprocessor = CppPreprocessor()
        error_msg = "error: null pointer dereference"
        error_type = preprocessor.extract_error_type(error_msg)
        assert error_type == "Null Pointer Dereference"

    def test_extract_error_type_uninitialized(self):
        """Test detecting uninitialized variable"""
        preprocessor = CppPreprocessor()
        error_msg = "warning: 'x' is used uninitialized"
        error_type = preprocessor.extract_error_type(error_msg)
        assert error_type == "Uninitialized Variable"

    def test_extract_error_type_type_mismatch(self):
        """Test detecting type mismatch"""
        preprocessor = CppPreprocessor()
        error_msg = "error: cannot convert 'int*' to 'double*'"
        error_type = preprocessor.extract_error_type(error_msg)
        assert error_type == "Type Mismatch"

    def test_extract_error_type_unknown(self):
        """Test unknown error type"""
        preprocessor = CppPreprocessor()
        error_msg = "some random error"
        error_type = preprocessor.extract_error_type(error_msg)
        assert error_type == "Unknown Error"

    def test_extract_error_message(self):
        """Test extracting error message"""
        preprocessor = CppPreprocessor()

        stderr = """test.cpp: In function 'int main()':
test.cpp:5:10: error: invalid conversion from 'const char*' to 'int'
     int x = "string";
          ^"""

        error_msg = preprocessor.extract_error_message(stderr)
        assert "error:" in error_msg.lower()

    def test_preprocess_valid_code(self):
        """Test preprocessing valid code"""
        preprocessor = CppPreprocessor()
        code = '''#include <iostream>
using namespace std;

int main() {
    cout << "Test" << endl;
    return 0;
}'''

        result = preprocessor.preprocess(code)
        assert result['success'] is True
        assert result['error_type'] == "No Error"

    def test_preprocess_error_code(self):
        """Test preprocessing code with errors"""
        preprocessor = CppPreprocessor()
        code = '''#include <iostream>
using namespace std;

int main() {
    int x = "string";
    return 0;
}'''

        result = preprocessor.preprocess(code)
        assert result['success'] is False
        assert result['error_type'] != "No Error"
        assert result['compiler_message'] != ""

    def test_preprocess_batch(self):
        """Test preprocessing multiple code samples"""
        preprocessor = CppPreprocessor()
        codes = [
            '''#include <iostream>
int main() { return 0; }''',
            '''#include <iostream>
int main() { int x = "error"; return 0; }'''
        ]

        results = preprocessor.preprocess_batch(codes)
        assert len(results) == 2
        assert results[0]['success'] is True
        assert results[1]['success'] is False

    def test_compile_timeout(self):
        """Test compilation timeout"""
        preprocessor = CppPreprocessor(timeout=1)

        # This should compile quickly, so won't timeout
        code = '''#include <iostream>
int main() { return 0; }'''

        success, stdout, stderr = preprocessor.compile_code(code)
        # Should succeed without timeout
        assert success is True

    def test_save_preprocessed_data(self, tmp_path):
        """Test saving preprocessed data"""
        preprocessor = CppPreprocessor()
        data = [
            {'code': 'test1', 'error': 'none'},
            {'code': 'test2', 'error': 'some error'}
        ]

        output_file = tmp_path / "preprocessed.json"
        preprocessor.save_preprocessed_data(data, str(output_file))

        assert output_file.exists()

        import json
        with open(output_file, 'r') as f:
            loaded_data = json.load(f)

        assert loaded_data == data
