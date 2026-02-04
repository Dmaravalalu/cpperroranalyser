"""
Model Training Script with LoRA
Fine-tune CodeLlama for C++ error explanation generation
"""
import os
import json
import torch
from torch.utils.data import Dataset, DataLoader
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling,
    BitsAndBytesConfig
)
from peft import (
    LoraConfig,
    get_peft_model,
    prepare_model_for_kbit_training,
    TaskType
)
from typing import List, Dict
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CppErrorDataset(Dataset):
    """Custom Dataset for C++ error examples"""

    def __init__(
        self,
        data_path: str,
        tokenizer,
        max_length: int = 512
    ):
        """
        Initialize dataset

        Args:
            data_path: Path to JSON dataset file
            tokenizer: Hugging Face tokenizer
            max_length: Maximum sequence length
        """
        self.tokenizer = tokenizer
        self.max_length = max_length

        # Load data
        with open(data_path, 'r', encoding='utf-8') as f:
            self.data = json.load(f)

        logger.info(f"Loaded {len(self.data)} examples from {data_path}")

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        """Get a single example"""
        example = self.data[idx]

        # Format input
        input_text = self._format_input(example)

        # Tokenize
        encoding = self.tokenizer(
            input_text,
            max_length=self.max_length,
            padding='max_length',
            truncation=True,
            return_tensors='pt'
        )

        return {
            'input_ids': encoding['input_ids'].squeeze(),
            'attention_mask': encoding['attention_mask'].squeeze(),
            'labels': encoding['input_ids'].squeeze()
        }

    def _format_input(self, example: Dict) -> str:
        """
        Format example into input text

        Args:
            example: Single data example

        Returns:
            Formatted input string
        """
        input_text = (
            f"Error Type: {example.get('error_type', 'Unknown')}\n"
            f"Line Number: {example.get('line_number', 'N/A')}\n"
            f"Error Message: {example.get('compiler_message', 'N/A')}\n"
            f"Code:\n{example.get('code_snippet', '')}\n\n"
            f"Explanation: {example.get('explanation', '')}"
        )
        return input_text

class ModelTrainer:
    """Train CodeLlama with LoRA"""

    def __init__(
        self,
        model_name: str = "codellama/CodeLlama-7b-hf",
        output_dir: str = "../models/fine_tuned_model",
        use_8bit: bool = True
    ):
        """
        Initialize trainer

        Args:
            model_name: Hugging Face model name
            output_dir: Directory to save trained model
            use_8bit: Use 8-bit quantization
        """
        self.model_name = model_name
        self.output_dir = output_dir
        self.use_8bit = use_8bit

        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        # Load tokenizer
        logger.info(f"Loading tokenizer from {model_name}...")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)

        # Set pad token if not exists
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        # Load model
        logger.info(f"Loading model from {model_name}...")
        self.model = self._load_model()

        # Apply LoRA
        logger.info("Applying LoRA configuration...")
        self.model = self._apply_lora()

    def _load_model(self):
        """Load base model with optional quantization"""
        model_kwargs = {
            'pretrained_model_name_or_path': self.model_name,
            'device_map': 'auto',
        }

        if self.use_8bit:
            # Use 4-bit quantization config for better compatibility
            bnb_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_use_double_quant=True,
            )
            model_kwargs['quantization_config'] = bnb_config
        else:
            model_kwargs['torch_dtype'] = torch.float16

        model = AutoModelForCausalLM.from_pretrained(**model_kwargs)

        # Prepare for k-bit training if using quantization
        if self.use_8bit:
            model = prepare_model_for_kbit_training(model)

        return model

    def _apply_lora(self):
        """Apply LoRA configuration to model"""
        lora_config = LoraConfig(
            r=16,                    # LoRA rank
            lora_alpha=32,           # LoRA alpha
            target_modules=[         # Modules to apply LoRA
                "q_proj",
                "v_proj",
            ],
            lora_dropout=0.05,       # Dropout probability
            bias="none",
            task_type=TaskType.CAUSAL_LM
        )

        model = get_peft_model(self.model, lora_config)
        model.print_trainable_parameters()

        return model

    def train(
        self,
        train_data_path: str,
        val_data_path: str,
        batch_size: int = 4,
        num_epochs: int = 3,
        learning_rate: float = 3e-4,
        warmup_steps: int = 100,
        logging_steps: int = 10,
        save_steps: int = 100
    ):
        """
        Train the model

        Args:
            train_data_path: Path to training data JSON
            val_data_path: Path to validation data JSON
            batch_size: Training batch size
            num_epochs: Number of training epochs
            learning_rate: Learning rate
            warmup_steps: Number of warmup steps
            logging_steps: Log every N steps
            save_steps: Save checkpoint every N steps
        """
        # Create datasets
        logger.info("Creating datasets...")
        train_dataset = CppErrorDataset(
            train_data_path,
            self.tokenizer
        )
        val_dataset = CppErrorDataset(
            val_data_path,
            self.tokenizer
        )

        # Data collator
        data_collator = DataCollatorForLanguageModeling(
            tokenizer=self.tokenizer,
            mlm=False
        )

        # Training arguments
        training_args = TrainingArguments(
            output_dir=self.output_dir,
            num_train_epochs=num_epochs,
            per_device_train_batch_size=batch_size,
            per_device_eval_batch_size=batch_size,
            warmup_steps=warmup_steps,
            learning_rate=learning_rate,
            fp16=True,
            logging_steps=logging_steps,
            eval_strategy="steps",  # Changed from evaluation_strategy in newer transformers
            eval_steps=save_steps,
            save_steps=save_steps,
            save_total_limit=3,
            load_best_model_at_end=True,
            report_to="none",  # Disable wandb, tensorboard (changed from list)
            gradient_accumulation_steps=16,  # Increased to compensate for smaller batch size
            lr_scheduler_type="cosine",
            max_grad_norm=0.3,  # Gradient clipping for stability
        )

        # Create trainer
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
            data_collator=data_collator,
        )

        # Train
        logger.info("Starting training...")
        trainer.train()

        # Save final model
        logger.info(f"Saving model to {self.output_dir}...")
        trainer.save_model(self.output_dir)
        self.tokenizer.save_pretrained(self.output_dir)

        logger.info("Training complete!")

    def evaluate(self, test_data_path: str):
        """
        Evaluate model on test set

        Args:
            test_data_path: Path to test data JSON
        """
        logger.info("Evaluating model...")

        test_dataset = CppErrorDataset(
            test_data_path,
            self.tokenizer
        )

        # Simple evaluation: generate explanations for a few examples
        self.model.eval()

        num_samples = min(5, len(test_dataset))
        logger.info(f"Generating explanations for {num_samples} test samples...")

        for i in range(num_samples):
            example = test_dataset.data[i]

            # Format input without explanation
            input_text = (
                f"Error Type: {example.get('error_type', 'Unknown')}\n"
                f"Line Number: {example.get('line_number', 'N/A')}\n"
                f"Error Message: {example.get('compiler_message', 'N/A')}\n"
                f"Code:\n{example.get('code_snippet', '')}\n\n"
                f"Explanation:"
            )

            # Generate
            inputs = self.tokenizer(input_text, return_tensors='pt').to(self.model.device)

            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=256,
                    temperature=0.7,
                    do_sample=True,
                    top_p=0.95
                )

            generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            explanation = generated_text.split("Explanation:")[-1].strip()

            logger.info(f"\n{'='*60}")
            logger.info(f"Example {i+1}:")
            logger.info(f"Error Type: {example['error_type']}")
            logger.info(f"\nGenerated Explanation:\n{explanation}")
            logger.info(f"\nGround Truth:\n{example.get('explanation', 'N/A')}")
            logger.info(f"{'='*60}\n")

def main():
    """Main training function"""
    import sys

    # Check for GPU
    if torch.cuda.is_available():
        logger.info(f"GPU available: {torch.cuda.get_device_name(0)}")
    else:
        logger.warning("No GPU available. Training will be slow on CPU.")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(0)

    # Paths
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    train_path = os.path.join(data_dir, "train.json")
    val_path = os.path.join(data_dir, "val.json")
    test_path = os.path.join(data_dir, "test.json")

    # Check if data files exist
    if not all(os.path.exists(p) for p in [train_path, val_path, test_path]):
        logger.error("Dataset files not found. Please run dataset_generator.py and dataset_balancer.py first.")
        sys.exit(1)

    # Initialize trainer
    trainer = ModelTrainer(
        model_name="codellama/CodeLlama-7b-hf",
        output_dir=os.path.join(os.path.dirname(__file__), "..", "models", "fine_tuned_model"),
        use_8bit=True  # Enable 8-bit for memory efficiency
    )

    # Train
    trainer.train(
        train_data_path=train_path,
        val_data_path=val_path,
        batch_size=1,  # Reduced from 4 to 1 for memory
        num_epochs=3,
        learning_rate=3e-4
    )

    # Evaluate
    trainer.evaluate(test_path)

if __name__ == "__main__":
    main()