"""
Dataset Generator for C++ Error Analysis System
Generates synthetic dataset of C++ errors with explanations
"""
import json
import random
from typing import List, Dict

class DatasetGenerator:
    """Generate synthetic C++ error examples"""

    def __init__(self):
        self.dataset = []
        self.error_id_counter = 1

    def generate_segmentation_fault_examples(self, count: int = 50) -> None:
        """Generate segmentation fault examples"""
        templates = [
            # Null pointer dereference
            {
                'code': '''#include <iostream>
using namespace std;

int main() {
    int* ptr = nullptr;
    *ptr = 10;  // Dereferencing null pointer
    return 0;
}''',
                'line': 6,
                'message': 'Segmentation fault (core dumped)',
                'explanation': '''This code causes a segmentation fault due to null pointer dereference.

Cause: The pointer 'ptr' is initialized to nullptr, and then dereferenced at line 6.
Implications: Dereferencing a null pointer leads to undefined behavior and typically crashes the program.
Fix: Always check if a pointer is null before dereferencing. Initialize pointers to valid memory addresses using 'new' or by taking the address of an existing variable.'''
            },
            # Dangling pointer
            {
                'code': '''#include <iostream>
using namespace std;

int main() {
    int* ptr = new int(5);
    delete ptr;
    *ptr = 10;  // Using dangling pointer
    return 0;
}''',
                'line': 7,
                'message': 'Segmentation fault (core dumped)',
                'explanation': '''This code causes a segmentation fault due to accessing a dangling pointer.

Cause: The pointer 'ptr' points to memory that was deallocated by 'delete' at line 6, but is then accessed at line 7.
Implications: Accessing deallocated memory leads to undefined behavior, data corruption, or crashes.
Fix: Set the pointer to nullptr after deleting it, or avoid using the pointer after deletion. Use smart pointers (unique_ptr, shared_ptr) to manage memory automatically.'''
            },
            # Invalid memory access
            {
                'code': '''#include <iostream>
using namespace std;

int main() {
    int arr[5];
    int* ptr = &arr[5];  // Points beyond array
    cout << *ptr << endl;  // Invalid access
    return 0;
}''',
                'line': 7,
                'message': 'Segmentation fault (core dumped)',
                'explanation': '''This code causes a segmentation fault due to invalid memory access.

Cause: The pointer is set to an address beyond the array bounds, and dereferenced.
Implications: Accessing memory outside allocated bounds is undefined behavior.
Fix: Ensure pointer arithmetic and array indexing stay within bounds. Use std::array or std::vector with bounds checking.'''
            }
        ]

        for i in range(count):
            template = random.choice(templates)
            example = {
                'error_id': f'SEG_{self.error_id_counter:04d}',
                'error_type': 'Segmentation Fault',
                'code_snippet': template['code'],
                'line_number': template['line'],
                'compiler_message': template['message'],
                'explanation': template['explanation']
            }
            self.dataset.append(example)
            self.error_id_counter += 1

    def generate_out_of_bounds_examples(self, count: int = 50) -> None:
        """Generate out-of-bounds access examples"""
        templates = [
            {
                'code': '''#include <iostream>
using namespace std;

int main() {
    int arr[5] = {1, 2, 3, 4, 5};
    cout << arr[10] << endl;  // Out of bounds
    return 0;
}''',
                'line': 6,
                'message': 'warning: array subscript 10 is above array bounds',
                'explanation': '''This code attempts to access an array element beyond its allocated size.

Cause: The array 'arr' has only 5 elements (indices 0-4), but the code tries to access index 10.
Implications: Accessing out-of-bounds indices leads to undefined behavior, reading garbage values, or crashes.
Fix: Ensure array indices are within valid range [0, size-1]. Use std::vector with .at() for bounds checking, or validate indices before access.'''
            },
            {
                'code': '''#include <iostream>
using namespace std;

int main() {
    int arr[3];
    for (int i = 0; i <= 3; i++) {
        arr[i] = i;  // Index 3 is out of bounds
    }
    return 0;
}''',
                'line': 7,
                'message': 'warning: array subscript 3 is above array bounds',
                'explanation': '''This code has an off-by-one error in the loop condition.

Cause: The loop condition 'i <= 3' allows i to reach 3, but valid indices for a 3-element array are 0-2.
Implications: Writing to arr[3] overwrites adjacent memory, causing corruption or crashes.
Fix: Change the loop condition to 'i < 3'. Always use < (not <=) when iterating with array size as the limit.'''
            },
            {
                'code': '''#include <iostream>
using namespace std;

int main() {
    int arr[5];
    int index = -1;
    arr[index] = 10;  // Negative index
    return 0;
}''',
                'line': 7,
                'message': 'warning: array subscript -1 is below array bounds',
                'explanation': '''This code uses a negative array index.

Cause: The index variable is -1, which is outside the valid range for array indexing.
Implications: Negative indices access memory before the array, causing undefined behavior.
Fix: Validate that indices are non-negative and within bounds before array access. Use unsigned types for indices when appropriate.'''
            }
        ]

        for i in range(count):
            template = random.choice(templates)
            example = {
                'error_id': f'OOB_{self.error_id_counter:04d}',
                'error_type': 'Out-of-Bounds Access',
                'code_snippet': template['code'],
                'line_number': template['line'],
                'compiler_message': template['message'],
                'explanation': template['explanation']
            }
            self.dataset.append(example)
            self.error_id_counter += 1

    def generate_buffer_overflow_examples(self, count: int = 50) -> None:
        """Generate buffer overflow examples"""
        templates = [
            {
                'code': '''#include <iostream>
#include <cstring>
using namespace std;

int main() {
    char buffer[10];
    strcpy(buffer, "This is a very long string");  // Buffer overflow
    return 0;
}''',
                'line': 7,
                'message': 'warning: __builtin_memcpy writing 27 bytes into a region of size 10',
                'explanation': '''This code causes a buffer overflow by copying too much data.

Cause: The string is 27 characters long but buffer can only hold 10 characters.
Implications: Writing beyond buffer bounds overwrites adjacent memory, causing crashes or security vulnerabilities.
Fix: Use strncpy with size limit, or better yet, use std::string instead of char arrays. Always validate input size before copying.'''
            },
            {
                'code': '''#include <iostream>
using namespace std;

int main() {
    char name[5];
    cin >> name;  // No size limit on input
    cout << name << endl;
    return 0;
}''',
                'line': 6,
                'message': 'potential buffer overflow',
                'explanation': '''This code is vulnerable to buffer overflow from user input.

Cause: Using cin >> without size limits allows user to input strings longer than the buffer.
Implications: Excessive input overwrites adjacent memory, leading to crashes or exploits.
Fix: Use cin.get(name, sizeof(name)) or cin.getline() with size limits. Better: use std::string which handles sizing automatically.'''
            }
        ]

        for i in range(count):
            template = random.choice(templates)
            example = {
                'error_id': f'BOF_{self.error_id_counter:04d}',
                'error_type': 'Buffer Overflow',
                'code_snippet': template['code'],
                'line_number': template['line'],
                'compiler_message': template['message'],
                'explanation': template['explanation']
            }
            self.dataset.append(example)
            self.error_id_counter += 1

    def generate_memory_leak_examples(self, count: int = 50) -> None:
        """Generate memory leak examples"""
        templates = [
            {
                'code': '''#include <iostream>
using namespace std;

int main() {
    int* ptr = new int[100];
    // Missing delete[] - memory leak
    return 0;
}''',
                'line': 5,
                'message': 'memory leak detected',
                'explanation': '''This code causes a memory leak by not freeing allocated memory.

Cause: Memory is allocated with 'new[]' but never deallocated with 'delete[]'.
Implications: Memory leaks cause the program to consume increasing amounts of memory, eventually leading to performance issues or crashes.
Fix: Always match 'new' with 'delete' and 'new[]' with 'delete[]'. Better: use smart pointers (unique_ptr, shared_ptr) or STL containers that manage memory automatically.'''
            },
            {
                'code': '''#include <iostream>
using namespace std;

void allocate() {
    int* data = new int(42);
    // Function returns without deleting
}

int main() {
    allocate();
    return 0;
}''',
                'line': 5,
                'message': 'memory leak detected',
                'explanation': '''This code leaks memory when the function returns.

Cause: Local pointer 'data' goes out of scope without deleting the allocated memory.
Implications: Each function call leaks memory, accumulating over time.
Fix: Delete allocated memory before returning, or use std::unique_ptr which automatically deletes when going out of scope.'''
            }
        ]

        for i in range(count):
            template = random.choice(templates)
            example = {
                'error_id': f'MLK_{self.error_id_counter:04d}',
                'error_type': 'Memory Leak',
                'code_snippet': template['code'],
                'line_number': template['line'],
                'compiler_message': template['message'],
                'explanation': template['explanation']
            }
            self.dataset.append(example)
            self.error_id_counter += 1

    def generate_null_pointer_examples(self, count: int = 50) -> None:
        """Generate null pointer dereference examples"""
        templates = [
            {
                'code': '''#include <iostream>
using namespace std;

int main() {
    int* ptr = nullptr;
    cout << *ptr << endl;  // Null pointer dereference
    return 0;
}''',
                'line': 6,
                'message': 'null pointer dereference',
                'explanation': '''This code dereferences a null pointer.

Cause: The pointer is explicitly set to nullptr and then dereferenced.
Implications: Dereferencing null pointers causes segmentation faults and program crashes.
Fix: Always check if (ptr != nullptr) before dereferencing. Initialize pointers to valid addresses or use references when null is not needed.'''
            }
        ]

        for i in range(count):
            template = random.choice(templates)
            example = {
                'error_id': f'NPD_{self.error_id_counter:04d}',
                'error_type': 'Null Pointer Dereference',
                'code_snippet': template['code'],
                'line_number': template['line'],
                'compiler_message': template['message'],
                'explanation': template['explanation']
            }
            self.dataset.append(example)
            self.error_id_counter += 1

    def generate_uninitialized_variable_examples(self, count: int = 50) -> None:
        """Generate uninitialized variable examples"""
        templates = [
            {
                'code': '''#include <iostream>
using namespace std;

int main() {
    int x;
    cout << x << endl;  // Using uninitialized variable
    return 0;
}''',
                'line': 6,
                'message': 'warning: x is used uninitialized',
                'explanation': '''This code uses an uninitialized variable.

Cause: Variable 'x' is declared but not assigned a value before use.
Implications: Uninitialized variables contain garbage values, leading to unpredictable behavior.
Fix: Always initialize variables at declaration: int x = 0; or int x{0};. Use compiler warnings (-Wall -Wextra) to catch these issues.'''
            },
            {
                'code': '''#include <iostream>
using namespace std;

int main() {
    int arr[5];
    for (int i = 0; i < 5; i++) {
        cout << arr[i] << " ";  // Uninitialized array
    }
    return 0;
}''',
                'line': 7,
                'message': 'warning: uninitialized variable usage',
                'explanation': '''This code reads from an uninitialized array.

Cause: Array elements are not initialized before reading.
Implications: Array contains random garbage values from memory.
Fix: Initialize array at declaration: int arr[5] = {0}; or int arr[5]{}; for zero-initialization.'''
            }
        ]

        for i in range(count):
            template = random.choice(templates)
            example = {
                'error_id': f'UNI_{self.error_id_counter:04d}',
                'error_type': 'Uninitialized Variable',
                'code_snippet': template['code'],
                'line_number': template['line'],
                'compiler_message': template['message'],
                'explanation': template['explanation']
            }
            self.dataset.append(example)
            self.error_id_counter += 1

    def generate_type_mismatch_examples(self, count: int = 50) -> None:
        """Generate type mismatch examples"""
        templates = [
            {
                'code': '''#include <iostream>
using namespace std;

int main() {
    int x = 5;
    double* ptr = &x;  // Type mismatch
    return 0;
}''',
                'line': 6,
                'message': 'error: cannot convert int* to double*',
                'explanation': '''This code has a type mismatch in pointer assignment.

Cause: Trying to assign an int* to a double* without proper casting.
Implications: Type mismatches can lead to incorrect memory interpretation and undefined behavior.
Fix: Use proper types: double* ptr = new double(x); or use static_cast if conversion is intended and safe.'''
            },
            {
                'code': '''#include <iostream>
using namespace std;

void printInt(int x) {
    cout << x << endl;
}

int main() {
    printInt("Hello");  // Type mismatch
    return 0;
}''',
                'line': 9,
                'message': 'error: cannot convert const char* to int',
                'explanation': '''This code passes wrong type to function.

Cause: Function expects int but receives const char* (string literal).
Implications: Type mismatches in function calls cause compilation errors or unexpected behavior.
Fix: Pass correct type: printInt(42); or create an overload for string parameter.'''
            }
        ]

        for i in range(count):
            template = random.choice(templates)
            example = {
                'error_id': f'TYP_{self.error_id_counter:04d}',
                'error_type': 'Type Mismatch',
                'code_snippet': template['code'],
                'line_number': template['line'],
                'compiler_message': template['message'],
                'explanation': template['explanation']
            }
            self.dataset.append(example)
            self.error_id_counter += 1

    def generate_all(self, examples_per_category: int = 100) -> None:
        """Generate all error categories"""
        print(f"Generating {examples_per_category} examples per category...")

        self.generate_segmentation_fault_examples(examples_per_category)
        print(f"Generated {examples_per_category} segmentation fault examples")

        self.generate_out_of_bounds_examples(examples_per_category)
        print(f"Generated {examples_per_category} out-of-bounds examples")

        self.generate_buffer_overflow_examples(examples_per_category)
        print(f"Generated {examples_per_category} buffer overflow examples")

        self.generate_memory_leak_examples(examples_per_category)
        print(f"Generated {examples_per_category} memory leak examples")

        self.generate_null_pointer_examples(examples_per_category)
        print(f"Generated {examples_per_category} null pointer examples")

        self.generate_uninitialized_variable_examples(examples_per_category)
        print(f"Generated {examples_per_category} uninitialized variable examples")

        self.generate_type_mismatch_examples(examples_per_category)
        print(f"Generated {examples_per_category} type mismatch examples")

        print(f"\nTotal examples generated: {len(self.dataset)}")

    def save_dataset(self, filename: str) -> None:
        """Save dataset to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.dataset, f, indent=2, ensure_ascii=False)
        print(f"Dataset saved to {filename}")

    def get_dataset(self) -> List[Dict]:
        """Return the generated dataset"""
        return self.dataset

if __name__ == "__main__":
    import os

    # Create data directory if it doesn't exist
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    os.makedirs(data_dir, exist_ok=True)

    # Generate dataset
    generator = DatasetGenerator()
    generator.generate_all(examples_per_category=100)

    # Save to file
    output_file = os.path.join(data_dir, "cpp_errors_dataset.json")
    generator.save_dataset(output_file)

    print("\nDataset generation complete!")
