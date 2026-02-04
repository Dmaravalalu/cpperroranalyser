"""
FastAPI backend for C++ Error Analysis and Explanation System
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import subprocess
import os
import tempfile
import re
from typing import Optional
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="C++ Error Analyzer API")

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Lazy loading for model
model = None
tokenizer = None

class CodeRequest(BaseModel):
    """Request model for code analysis"""
    code: str

class AnalysisResponse(BaseModel):
    """Response model for code analysis"""
    success: bool
    error_detected: bool
    error_type: Optional[str] = None
    line_number: Optional[int] = None
    compiler_message: Optional[str] = None
    explanation: Optional[str] = None

def load_model():
    """Lazy load the fine-tuned model and tokenizer"""
    global model, tokenizer
    if model is None:
        logger.info("Loading model...")
        try:
            from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
            from peft import PeftModel
            import torch

            # Path to fine-tuned LoRA adapter
            adapter_path = os.path.join(os.path.dirname(__file__), "..", "models", "fine_tuned_model")

            if os.path.exists(adapter_path):
                logger.info("Loading tokenizer...")
                tokenizer = AutoTokenizer.from_pretrained(adapter_path)

                logger.info("Loading base CodeLlama model with 4-bit quantization...")
                # Use 4-bit quantization for memory efficiency
                bnb_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_quant_type="nf4",
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_use_double_quant=True,
                )

                # Load base model
                base_model = AutoModelForCausalLM.from_pretrained(
                    "codellama/CodeLlama-7b-hf",
                    quantization_config=bnb_config,
                    device_map="auto",
                    trust_remote_code=True
                )

                logger.info("Loading LoRA adapter weights...")
                # Load LoRA adapter
                model = PeftModel.from_pretrained(base_model, adapter_path)
                model.eval()  # Set to evaluation mode

                logger.info("Model loaded successfully!")
            else:
                logger.warning("Model not found. Using placeholder response.")
                model = "placeholder"
                tokenizer = "placeholder"
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            import traceback
            logger.error(traceback.format_exc())
            model = "placeholder"
            tokenizer = "placeholder"

def compile_code(code: str) -> tuple[bool, str, Optional[int]]:
    """
    Compile C++ code using MinGW-w64 and capture errors

    Args:
        code: C++ source code string

    Returns:
        Tuple of (success, error_message, line_number)
    """
    try:
        # Static analysis for common errors
        static_errors = []

        # Check for obvious out-of-bounds access with constant indices
        lines = code.split('\n')
        arrays = {}  # Store array names and sizes

        # First pass: find array declarations (type name[size] pattern)
        for i, line in enumerate(lines, 1):
            # Match array declarations like "int arr[5]" but not accesses like "arr[3]"
            array_decl = re.search(r'(?:int|char|float|double|long|short|unsigned|bool)\s+(\w+)\s*\[\s*(\d+)\s*\]', line)
            if array_decl:
                array_name = array_decl.group(1)
                array_size = int(array_decl.group(2))
                arrays[array_name] = array_size

        # Second pass: check for out-of-bounds accesses
        for j, check_line in enumerate(lines, 1):
            for array_name, array_size in arrays.items():
                # Match array access (not declaration) - look for name[index] without type prefix
                access_pattern = rf'(?<!int\s)(?<!char\s)(?<!float\s)(?<!double\s){array_name}\s*\[\s*(\d+)\s*\]'
                access_match = re.search(access_pattern, check_line)
                if access_match:
                    index = int(access_match.group(1))
                    if index >= array_size:
                        static_errors.append((j, f"warning: array subscript {index} is above array bounds of '{array_name}[{array_size}]'"))

        if static_errors:
            line_num, error_msg = static_errors[0]
            return False, error_msg, line_num

        # Create temporary file for C++ code
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cpp', delete=False) as f:
            temp_cpp_file = f.name
            f.write(code)

        # Create temporary executable name
        temp_exe_file = temp_cpp_file.replace('.cpp', '.exe')

        # Compile using g++ with additional warning flags
        result = subprocess.run(
            ['g++', temp_cpp_file, '-o', temp_exe_file, '-Wall', '-Wextra',
             '-Warray-bounds', '-Wuninitialized', '-Wmaybe-uninitialized'],
            capture_output=True,
            text=True,
            timeout=10
        )

        # Clean up temporary files
        try:
            os.unlink(temp_cpp_file)
            if os.path.exists(temp_exe_file):
                os.unlink(temp_exe_file)
        except:
            pass

        # Check for errors or important warnings
        has_error = result.returncode != 0
        has_warning = 'warning:' in result.stderr.lower()

        if result.returncode == 0 and not has_warning:
            # Compilation successful with no warnings
            return True, "Code compiled successfully", None
        else:
            # Extract error/warning message and line number
            error_message = result.stderr if result.stderr else result.stdout
            line_number = None

            # Parse line number from compiler output
            match = re.search(r':(\d+):\d+:', error_message)
            if match:
                line_number = int(match.group(1))

            return False, error_message, line_number

    except subprocess.TimeoutExpired:
        return False, "Compilation timeout", None
    except FileNotFoundError:
        return False, "g++ compiler not found. Please install MinGW-w64.", None
    except Exception as e:
        logger.error(f"Compilation error: {e}")
        return False, f"Compilation error: {str(e)}", None

def detect_error_type(error_message: str, code: str) -> str:
    """
    Detect error type from compiler message and code

    Args:
        error_message: Compiler error message
        code: Source code

    Returns:
        Detected error type
    """
    error_message_lower = error_message.lower()

    if 'segmentation fault' in error_message_lower or 'sigsegv' in error_message_lower:
        return "Segmentation Fault"
    elif 'out of bounds' in error_message_lower or 'array subscript' in error_message_lower:
        return "Out-of-Bounds Access"
    elif 'buffer overflow' in error_message_lower:
        return "Buffer Overflow"
    elif 'memory leak' in error_message_lower:
        return "Memory Leak"
    elif 'null pointer' in error_message_lower or 'nullptr' in error_message_lower:
        return "Null Pointer Dereference"
    elif 'uninitialized' in error_message_lower:
        return "Uninitialized Variable"
    elif 'type mismatch' in error_message_lower or 'cannot convert' in error_message_lower:
        return "Type Mismatch"
    else:
        return "Compilation Error"

def generate_explanation(error_type: str, code: str, line_number: Optional[int],
                        compiler_message: str) -> str:
    """
    Generate explanation using the fine-tuned model

    Args:
        error_type: Type of error detected
        code: Source code
        line_number: Line where error occurred
        compiler_message: Compiler error message

    Returns:
        Generated explanation
    """
    load_model()

    if model == "placeholder":
        # Return placeholder explanation if model not loaded
        return (
            f"Error Type: {error_type}\n\n"
            f"The compiler detected an error at line {line_number if line_number else 'unknown'}.\n\n"
            f"Compiler Message: {compiler_message}\n\n"
            f"Note: The AI model is not yet loaded. Please train the model first using the training script."
        )

    try:
        import torch

        # Format input for model
        input_text = (
            f"Error Type: {error_type}\n"
            f"Line Number: {line_number}\n"
            f"Error Message: {compiler_message}\n"
            f"Code:\n{code}\n\n"
            f"Explanation:"
        )

        # Generate explanation
        inputs = tokenizer(input_text, return_tensors="pt", max_length=512, truncation=True)

        # Move inputs to the same device as model
        if hasattr(model, 'device'):
            inputs = {k: v.to(model.device) for k, v in inputs.items()}

        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=256,
                temperature=0.7,
                do_sample=True,
                top_p=0.95,
                pad_token_id=tokenizer.eos_token_id
            )

        explanation = tokenizer.decode(outputs[0], skip_special_tokens=True)
        # Extract only the generated part
        explanation = explanation.split("Explanation:")[-1].strip()

        return explanation

    except Exception as e:
        logger.error(f"Error generating explanation: {e}")
        return f"Error generating explanation: {str(e)}"

@app.get("/")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "C++ Error Analyzer API is running"}

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_code(request: CodeRequest):
    """
    Analyze C++ code and generate explanation

    Args:
        request: CodeRequest containing C++ code

    Returns:
        AnalysisResponse with analysis results
    """
    try:
        if not request.code or not request.code.strip():
            raise HTTPException(status_code=400, detail="Code cannot be empty")

        logger.info("Analyzing code...")

        # Compile code
        success, compiler_message, line_number = compile_code(request.code)

        if success:
            # No compilation errors
            return AnalysisResponse(
                success=True,
                error_detected=False,
                compiler_message="Code compiled successfully! No errors detected."
            )

        # Error detected
        error_type = detect_error_type(compiler_message, request.code)
        explanation = generate_explanation(
            error_type,
            request.code,
            line_number,
            compiler_message
        )

        return AnalysisResponse(
            success=True,
            error_detected=True,
            error_type=error_type,
            line_number=line_number,
            compiler_message=compiler_message,
            explanation=explanation
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing code: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
