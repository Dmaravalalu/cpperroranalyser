"""
Unit tests for dataset generator
"""
import pytest
import json
import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from dataset_generator import DatasetGenerator

class TestDatasetGenerator:
    """Test dataset generator functionality"""

    def test_initialization(self):
        """Test generator initialization"""
        gen = DatasetGenerator()
        assert gen.dataset == []
        assert gen.error_id_counter == 1

    def test_generate_segmentation_fault_examples(self):
        """Test segmentation fault example generation"""
        gen = DatasetGenerator()
        count = 10
        gen.generate_segmentation_fault_examples(count)

        assert len(gen.dataset) == count
        for example in gen.dataset:
            assert example['error_type'] == 'Segmentation Fault'
            assert 'error_id' in example
            assert 'code_snippet' in example
            assert 'line_number' in example
            assert 'compiler_message' in example
            assert 'explanation' in example

    def test_generate_out_of_bounds_examples(self):
        """Test out-of-bounds example generation"""
        gen = DatasetGenerator()
        count = 10
        gen.generate_out_of_bounds_examples(count)

        assert len(gen.dataset) == count
        for example in gen.dataset:
            assert example['error_type'] == 'Out-of-Bounds Access'

    def test_generate_buffer_overflow_examples(self):
        """Test buffer overflow example generation"""
        gen = DatasetGenerator()
        count = 10
        gen.generate_buffer_overflow_examples(count)

        assert len(gen.dataset) == count
        for example in gen.dataset:
            assert example['error_type'] == 'Buffer Overflow'

    def test_generate_memory_leak_examples(self):
        """Test memory leak example generation"""
        gen = DatasetGenerator()
        count = 10
        gen.generate_memory_leak_examples(count)

        assert len(gen.dataset) == count
        for example in gen.dataset:
            assert example['error_type'] == 'Memory Leak'

    def test_generate_null_pointer_examples(self):
        """Test null pointer example generation"""
        gen = DatasetGenerator()
        count = 10
        gen.generate_null_pointer_examples(count)

        assert len(gen.dataset) == count
        for example in gen.dataset:
            assert example['error_type'] == 'Null Pointer Dereference'

    def test_generate_uninitialized_variable_examples(self):
        """Test uninitialized variable example generation"""
        gen = DatasetGenerator()
        count = 10
        gen.generate_uninitialized_variable_examples(count)

        assert len(gen.dataset) == count
        for example in gen.dataset:
            assert example['error_type'] == 'Uninitialized Variable'

    def test_generate_type_mismatch_examples(self):
        """Test type mismatch example generation"""
        gen = DatasetGenerator()
        count = 10
        gen.generate_type_mismatch_examples(count)

        assert len(gen.dataset) == count
        for example in gen.dataset:
            assert example['error_type'] == 'Type Mismatch'

    def test_generate_all(self):
        """Test generating all categories"""
        gen = DatasetGenerator()
        examples_per_category = 10
        gen.generate_all(examples_per_category)

        # 7 categories * 10 examples = 70 total
        assert len(gen.dataset) == 7 * examples_per_category

        # Check all error types are present
        error_types = set(example['error_type'] for example in gen.dataset)
        expected_types = {
            'Segmentation Fault',
            'Out-of-Bounds Access',
            'Buffer Overflow',
            'Memory Leak',
            'Null Pointer Dereference',
            'Uninitialized Variable',
            'Type Mismatch'
        }
        assert error_types == expected_types

    def test_unique_error_ids(self):
        """Test that error IDs are unique"""
        gen = DatasetGenerator()
        gen.generate_all(10)

        error_ids = [example['error_id'] for example in gen.dataset]
        assert len(error_ids) == len(set(error_ids))

    def test_save_dataset(self, tmp_path):
        """Test saving dataset to file"""
        gen = DatasetGenerator()
        gen.generate_segmentation_fault_examples(5)

        output_file = tmp_path / "test_dataset.json"
        gen.save_dataset(str(output_file))

        assert output_file.exists()

        # Load and verify
        with open(output_file, 'r') as f:
            loaded_data = json.load(f)

        assert len(loaded_data) == 5
        assert loaded_data == gen.dataset

    def test_get_dataset(self):
        """Test getting dataset"""
        gen = DatasetGenerator()
        gen.generate_segmentation_fault_examples(5)

        dataset = gen.get_dataset()
        assert dataset == gen.dataset
        assert len(dataset) == 5
