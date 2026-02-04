"""
Data Preprocessing Module for C++ Error Analysis System
Handles compilation and error extraction from C++ code
"""
import subprocess
import tempfile
import os
import re
from typing import Tuple, Optional, Dict
import json

class CppPreprocessor:
    """Preprocess C++ code and extract error information"""

    def __init__(self, compiler_path: str = 'g++', timeout: int = 10):
        """
        Initialize preprocessor

        Args:
            compiler_path: Path to g++ compiler
            timeout: Compilation timeout in seconds
        """
        self.compiler_path = compiler_path
        self.timeout = timeout

    def compile_code(self, code: str) -> Tuple[bool, str, str]:
        """
        Compile C++ code using MinGW-w64

        Args:
            code: C++ source code string

        Returns:
            Tuple of (success, stdout, stderr)
        """
        temp_cpp_file = None
        temp_exe_file = None

        try:
            # Create temporary file for C++ code
            with tempfile.NamedTemporaryFile(
                mode='w',
                suffix='.cpp',
                delete=False,
                encoding='utf-8'
            ) as f:
                temp_cpp_file = f.name
                f.write(code)

            # Create temporary executable name
            temp_exe_file = temp_cpp_file.replace('.cpp', '.exe')

            # Compile using g++
            result = subprocess.run(
                [
                    self.compiler_path,
                    temp_cpp_file,
                    '-o', temp_exe_file,
                    '-Wall',           # Enable all warnings
                    '-Wextra',         # Extra warnings
                    '-std=c++17'       # C++17 standard
                ],
                capture_output=True,
                text=True,
                timeout=self.timeout
            )

            return (
                result.returncode == 0,
                result.stdout,
                result.stderr
            )

        except subprocess.TimeoutExpired:
            raise TimeoutError(f"Compilation timeout after {self.timeout} seconds")

        except FileNotFoundError:
            raise FileNotFoundError(
                f"Compiler '{self.compiler_path}' not found. "
                "Please install MinGW-w64."
            )

        finally:
            # Clean up temporary files
            if temp_cpp_file and os.path.exists(temp_cpp_file):
                try:
                    os.unlink(temp_cpp_file)
                except:
                    pass

            if temp_exe_file and os.path.exists(temp_exe_file):
                try:
                    os.unlink(temp_exe_file)
                except:
                    pass

    def extract_line_number(self, error_message: str) -> Optional[int]:
        """
        Extract line number from compiler error message

        Args:
            error_message: Compiler error message

        Returns:
            Line number or None if not found
        """
        # Pattern: filename.cpp:line:column: error type: message
        patterns = [
            r':(\d+):(\d+):',      # Standard GCC format
            r'line (\d+)',          # Alternative format
            r'\((\d+)\)',           # Parentheses format
        ]

        for pattern in patterns:
            match = re.search(pattern, error_message)
            if match:
                return int(match.group(1))

        return None

    def extract_error_type(self, error_message: str) -> str:
        """
        Extract or infer error type from compiler message

        Args:
            error_message: Compiler error message

        Returns:
            Detected error type
        """
        error_message_lower = error_message.lower()

        error_keywords = {
            'Segmentation Fault': [
                'segmentation fault', 'sigsegv', 'signal 11',
                'core dumped'
            ],
            'Out-of-Bounds Access': [
                'out of bounds', 'array subscript', 'index',
                'subscript is above', 'subscript is below'
            ],
            'Buffer Overflow': [
                'buffer overflow', 'writing', 'bytes into',
                'region of size', '__builtin_memcpy'
            ],
            'Memory Leak': [
                'memory leak', 'leak detected', 'not freed',
                'missing delete'
            ],
            'Null Pointer Dereference': [
                'null pointer', 'nullptr', 'null dereference',
                'dereferencing null'
            ],
            'Uninitialized Variable': [
                'uninitialized', 'used before', 'may be used',
                'not initialized'
            ],
            'Type Mismatch': [
                'type mismatch', 'cannot convert', 'incompatible',
                'invalid conversion', 'no matching function'
            ]
        }

        for error_type, keywords in error_keywords.items():
            if any(keyword in error_message_lower for keyword in keywords):
                return error_type

        # Check for error vs warning
        if 'error:' in error_message_lower:
            return 'Compilation Error'
        elif 'warning:' in error_message_lower:
            return 'Compilation Warning'

        return 'Unknown Error'

    def extract_error_message(self, stderr: str) -> str:
        """
        Extract clean error message from stderr

        Args:
            stderr: Standard error output from compiler

        Returns:
            Cleaned error message
        """
        if not stderr.strip():
            return "No error message"

        # Split into lines and filter out empty lines
        lines = [line.strip() for line in stderr.split('\n') if line.strip()]

        if not lines:
            return "No error message"

        # Return the first error or warning line
        for line in lines:
            if 'error:' in line.lower() or 'warning:' in line.lower():
                return line

        # If no explicit error/warning, return first non-empty line
        return lines[0]

    def preprocess(self, code: str) -> Dict:
        """
        Preprocess C++ code and extract error information

        Args:
            code: C++ source code

        Returns:
            Dictionary with preprocessed data
        """
        try:
            # Compile code
            success, stdout, stderr = self.compile_code(code)

            # Extract information
            line_number = self.extract_line_number(stderr) if stderr else None
            error_type = self.extract_error_type(stderr) if stderr else "No Error"
            compiler_message = self.extract_error_message(stderr) if stderr else "Code compiled successfully"

            return {
                'success': success,
                'error_type': error_type,
                'code_snippet': code,
                'line_number': line_number,
                'compiler_message': compiler_message,
                'explanation': ''  # To be filled by model or manually
            }

        except Exception as e:
            return {
                'success': False,
                'error_type': 'Preprocessing Error',
                'code_snippet': code,
                'line_number': None,
                'compiler_message': str(e),
                'explanation': ''
            }

    def preprocess_batch(self, code_samples: list) -> list:
        """
        Preprocess multiple code samples

        Args:
            code_samples: List of code strings

        Returns:
            List of preprocessed dictionaries
        """
        results = []
        for i, code in enumerate(code_samples):
            print(f"Processing sample {i+1}/{len(code_samples)}...")
            result = self.preprocess(code)
            results.append(result)

        return results

    def save_preprocessed_data(self, data: list, filename: str) -> None:
        """
        Save preprocessed data to JSON file

        Args:
            data: List of preprocessed dictionaries
            filename: Output filename
        """
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print(f"Preprocessed data saved to {filename}")

def test_preprocessor():
    """Test the preprocessor with sample code"""
    preprocessor = CppPreprocessor()

    # Test with valid code
    valid_code = '''#include <iostream>
using namespace std;

int main() {
    cout << "Hello, World!" << endl;
    return 0;
}'''

    print("Testing with valid code:")
    result = preprocessor.preprocess(valid_code)
    print(json.dumps(result, indent=2))
    print()

    # Test with error code
    error_code = '''#include <iostream>
using namespace std;

int main() {
    int arr[5] = {1, 2, 3, 4, 5};
    cout << arr[10] << endl;  // Out of bounds
    return 0;
}'''

    print("Testing with error code:")
    result = preprocessor.preprocess(error_code)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    test_preprocessor()
