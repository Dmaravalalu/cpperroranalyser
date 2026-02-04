"""
Dataset Balancing Module for C++ Error Analysis System
Balances dataset across different error categories
"""
import json
import random
from collections import Counter
from typing import List, Dict

class DatasetBalancer:
    """Balance dataset across error categories"""

    def __init__(self, dataset_path: str):
        """
        Initialize balancer with dataset

        Args:
            dataset_path: Path to JSON dataset file
        """
        self.dataset_path = dataset_path
        self.dataset = self.load_dataset()

    def load_dataset(self) -> List[Dict]:
        """Load dataset from JSON file"""
        try:
            with open(self.dataset_path, 'r', encoding='utf-8') as f:
                dataset = json.load(f)
            print(f"Loaded {len(dataset)} examples from {self.dataset_path}")
            return dataset
        except FileNotFoundError:
            print(f"Dataset file not found: {self.dataset_path}")
            return []
        except json.JSONDecodeError as e:
            print(f"Error decoding JSON: {e}")
            return []

    def analyze_distribution(self) -> Dict[str, int]:
        """
        Analyze distribution of error categories

        Returns:
            Dictionary mapping error types to counts
        """
        error_types = [example['error_type'] for example in self.dataset]
        distribution = Counter(error_types)

        print("\n" + "=" * 60)
        print("Dataset Distribution Analysis")
        print("=" * 60)

        for error_type, count in sorted(distribution.items()):
            percentage = (count / len(self.dataset)) * 100
            print(f"{error_type:30s}: {count:4d} ({percentage:5.2f}%)")

        print("=" * 60)
        print(f"Total examples: {len(self.dataset)}")
        print(f"Number of categories: {len(distribution)}")
        print(f"Min count: {min(distribution.values())}")
        print(f"Max count: {max(distribution.values())}")
        print(f"Average count: {sum(distribution.values()) / len(distribution):.2f}")
        print("=" * 60 + "\n")

        return dict(distribution)

    def balance_dataset(
        self,
        method: str = 'undersample',
        target_count: int = None,
        min_count: int = 50
    ) -> List[Dict]:
        """
        Balance dataset across categories

        Args:
            method: Balancing method ('undersample' or 'target')
            target_count: Target number of examples per category (for 'target' method)
            min_count: Minimum examples to keep per category

        Returns:
            Balanced dataset
        """
        # Group examples by error type
        error_groups = {}
        for example in self.dataset:
            error_type = example['error_type']
            if error_type not in error_groups:
                error_groups[error_type] = []
            error_groups[error_type].append(example)

        balanced_dataset = []

        if method == 'undersample':
            # Find minimum count across categories
            min_category_count = min(len(examples) for examples in error_groups.values())

            # Ensure we don't go below min_count
            sample_size = max(min_category_count, min_count)

            print(f"Undersampling to {sample_size} examples per category...")

            for error_type, examples in error_groups.items():
                if len(examples) >= sample_size:
                    # Randomly sample
                    sampled = random.sample(examples, sample_size)
                else:
                    # Keep all if less than sample size
                    sampled = examples

                balanced_dataset.extend(sampled)
                print(f"{error_type:30s}: {len(examples)} -> {len(sampled)}")

        elif method == 'target':
            if target_count is None:
                raise ValueError("target_count must be specified for 'target' method")

            print(f"Balancing to {target_count} examples per category...")

            for error_type, examples in error_groups.items():
                if len(examples) >= target_count:
                    # Undersample
                    sampled = random.sample(examples, target_count)
                elif len(examples) >= min_count:
                    # Keep as is (no oversampling in this simple implementation)
                    sampled = examples
                else:
                    # Keep all even if below min_count
                    sampled = examples

                balanced_dataset.extend(sampled)
                print(f"{error_type:30s}: {len(examples)} -> {len(sampled)}")

        else:
            raise ValueError(f"Unknown balancing method: {method}")

        return balanced_dataset

    def shuffle_dataset(self, dataset: List[Dict]) -> List[Dict]:
        """Shuffle dataset randomly"""
        shuffled = dataset.copy()
        random.shuffle(shuffled)
        return shuffled

    def split_dataset(
        self,
        dataset: List[Dict],
        train_ratio: float = 0.7,
        val_ratio: float = 0.15,
        test_ratio: float = 0.15
    ) -> tuple:
        """
        Split dataset into train, validation, and test sets

        Args:
            dataset: Dataset to split
            train_ratio: Ratio for training set
            val_ratio: Ratio for validation set
            test_ratio: Ratio for test set

        Returns:
            Tuple of (train_set, val_set, test_set)
        """
        if not abs(train_ratio + val_ratio + test_ratio - 1.0) < 0.001:
            raise ValueError("Ratios must sum to 1.0")

        # Shuffle first
        shuffled = self.shuffle_dataset(dataset)

        total = len(shuffled)
        train_size = int(total * train_ratio)
        val_size = int(total * val_ratio)

        train_set = shuffled[:train_size]
        val_set = shuffled[train_size:train_size + val_size]
        test_set = shuffled[train_size + val_size:]

        print(f"\nDataset split:")
        print(f"  Training:   {len(train_set):4d} ({len(train_set)/total*100:.1f}%)")
        print(f"  Validation: {len(val_set):4d} ({len(val_set)/total*100:.1f}%)")
        print(f"  Test:       {len(test_set):4d} ({len(test_set)/total*100:.1f}%)")
        print(f"  Total:      {total:4d}")

        return train_set, val_set, test_set

    def save_dataset(self, dataset: List[Dict], filename: str) -> None:
        """Save dataset to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(dataset, f, indent=2, ensure_ascii=False)
        print(f"\nSaved {len(dataset)} examples to {filename}")

def main():
    """Main function for dataset balancing"""
    import os

    # Paths
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    input_file = os.path.join(data_dir, "cpp_errors_dataset.json")
    output_dir = data_dir

    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    # Initialize balancer
    balancer = DatasetBalancer(input_file)

    if not balancer.dataset:
        print("No dataset loaded. Please run dataset_generator.py first.")
        return

    # Analyze original distribution
    print("\nOriginal Distribution:")
    balancer.analyze_distribution()

    # Balance dataset
    balanced_dataset = balancer.balance_dataset(
        method='undersample',
        min_count=50
    )

    # Shuffle
    balanced_dataset = balancer.shuffle_dataset(balanced_dataset)

    # Analyze balanced distribution
    print("\nBalanced Distribution:")
    temp_balancer = DatasetBalancer.__new__(DatasetBalancer)
    temp_balancer.dataset = balanced_dataset
    temp_balancer.analyze_distribution()

    # Split dataset
    train_set, val_set, test_set = balancer.split_dataset(
        balanced_dataset,
        train_ratio=0.7,
        val_ratio=0.15,
        test_ratio=0.15
    )

    # Save datasets
    balancer.save_dataset(
        balanced_dataset,
        os.path.join(output_dir, "cpp_errors_balanced.json")
    )
    balancer.save_dataset(
        train_set,
        os.path.join(output_dir, "train.json")
    )
    balancer.save_dataset(
        val_set,
        os.path.join(output_dir, "val.json")
    )
    balancer.save_dataset(
        test_set,
        os.path.join(output_dir, "test.json")
    )

    print("\nDataset balancing complete!")

if __name__ == "__main__":
    main()
