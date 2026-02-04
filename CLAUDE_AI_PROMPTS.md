# Claude AI Prompts for C++ Error Analysis System

This document contains all the prompts needed to build the C++ Error Analysis and Explanation System using Claude AI in VS Code.

---

## Table of Contents

1. [Initial Project Setup](#initial-project-setup)
2. [Dataset Generation](#dataset-generation)
3. [Data Preprocessing](#data-preprocessing)
4. [Dataset Balancing](#dataset-balancing)
5. [Model Training with LoRA](#model-training-with-lora)
6. [FastAPI Backend](#fastapi-backend)
7. [React Frontend](#react-frontend)
8. [Testing](#testing)
9. [Deployment](#deployment)
10. [Usage Tips](#usage-tips)

---

## Initial Project Setup

```
I need to build a C++ Error Analysis and Explanation System with the following components:

PROJECT OVERVIEW:
- A web-based system that analyzes C++ runtime errors and generates natural language explanations
- Uses CodeLlama fine-tuned with LoRA for generating explanations
- FastAPI backend for handling requests
- React.js frontend with Monaco Editor for code input
- MinGW-w64 for C++ compilation

ARCHITECTURE:
1. Backend (Python/FastAPI):
   - Endpoint: POST /analyze to receive C++ code
   - Compile code using MinGW-w64 and capture errors
   - Preprocess errors into JSON format
   - Use fine-tuned CodeLlama model for generating explanations
   - Return JSON response with explanation

2. Frontend (React.js):
   - Monaco Editor for C++ code input
   - Submit button to send code to backend
   - Display area for showing explanations
   - Error handling and loading states

3. Model Training:
   - Generate synthetic dataset of C++ errors (segmentation faults, buffer overflows, etc.)
   - Preprocess data into JSON format
   - Balance dataset across error categories
   - Fine-tune CodeLlama using LoRA with PEFT library

TECH STACK:
- Backend: Python 3.10, FastAPI, Uvicorn, PyTorch, Transformers, PEFT
- Frontend: React.js 18, Monaco Editor, Axios, Tailwind CSS
- ML: CodeLlama-7b, LoRA fine-tuning
- Compiler: MinGW-w64 (GCC)

Please help me start by creating:
1. Project directory structure
2. requirements.txt with all necessary Python dependencies
3. package.json for frontend dependencies
4. Basic FastAPI server setup with /analyze endpoint
5. Basic React app structure with Monaco Editor integration

Let's begin with the directory structure and then proceed step by step.
```

---

## Dataset Generation

```
Create a Python script for generating a synthetic dataset of C++ errors with the following specifications:

REQUIREMENTS:
- Generate examples for 7 error categories:
  1. Segmentation faults (null pointer dereference, dangling pointers)
  2. Out-of-bounds access (array index violations)
  3. Buffer overflows (writing beyond array bounds)
  4. Memory leaks (unfreed dynamic memory)
  5. Null pointer dereferences
  6. Uninitialized variables
  7. Type mismatches

- Each example should include:
  - error_id: unique identifier
  - error_type: category name
  - code_snippet: faulty C++ code
  - line_number: where error occurs
  - compiler_message: expected error message
  - explanation: pedagogical explanation (cause + implications + fix)

- Generate 50-100 examples per category
- Save to JSON file with proper formatting
- Include diverse manifestations of each error type

Create a DatasetGenerator class with methods for each error type and a save function.
```

---

## Data Preprocessing

```
Create a Python preprocessing module that:

1. Takes C++ code as input
2. Compiles it using MinGW-w64 (g++ command via subprocess)
3. Captures compiler output (stderr, stdout)
4. Extracts:
   - Line number where error occurred
   - Error message from compiler
   - Error type (if detectable)
5. Structures everything into JSON format:
   {
     "error_type": "...",
     "code_snippet": "...",
     "line_number": ...,
     "compiler_message": "...",
     "explanation": "..."
   }

Include error handling for:
- Compilation timeouts
- Invalid code
- Missing compiler
- Temporary file cleanup

Use regex to parse compiler output for line numbers and error messages.
```

---

## Dataset Balancing

```
Create a dataset balancing script that:

1. Loads the generated dataset from JSON file
2. Analyzes distribution of error categories using Counter
3. Implements balancing strategies:
   - Undersampling: randomly remove examples from over-represented classes
   - Target: uniform distribution or specified count per class
4. Maintains minimum 50 examples per category
5. Shuffles final balanced dataset
6. Saves to new JSON file

Include:
- analyze_distribution() method to print current counts
- balance_dataset() method with configurable target_count
- Visualization or report of before/after distribution
```

---

## Model Training with LoRA

```
Create a model training script using PyTorch, Transformers, and PEFT for fine-tuning CodeLlama with LoRA:

CONFIGURATION:
- Base model: "codellama/CodeLlama-7b-hf" from Hugging Face
- LoRA parameters:
  - rank (r): 16
  - alpha: 32
  - dropout: 0.05
  - target_modules: ["q_proj", "v_proj"]
- Training parameters:
  - Learning rate: 3e-4 with cosine decay
  - Batch size: 4
  - Epochs: 3-5 with early stopping
  - Optimizer: AdamW

DATASET FORMAT:
- Input: "Error Type: {type}\nLine Number: {line}\nError Message: {msg}\nCode:\n{code}\n\nExplanation:"
- Target: {explanation}

Include:
- Custom Dataset class for loading JSON data
- DataLoader with batching
- Training loop with loss tracking
- Checkpoint saving every epoch
- Validation on held-out set
- Final model saving with tokenizer
```

---

## FastAPI Backend

```
Create a FastAPI backend application with the following:

ENDPOINTS:
1. GET / - Health check endpoint
2. POST /analyze - Main endpoint for code analysis
   - Request body: { "code": "C++ code string" }
   - Response: {
       "success": bool,
       "error_detected": bool,
       "error_type": str (optional),
       "line_number": int (optional),
       "compiler_message": str (optional),
       "explanation": str (optional)
     }

FEATURES:
- CORS middleware for frontend communication
- Pydantic models for request/response validation
- Lazy loading of fine-tuned CodeLlama model
- compile_code() function using subprocess to run g++
- generate_explanation() function for model inference
- Error handling for:
  - Invalid code format
  - Compilation timeout
  - Model inference failures
- Logging for debugging

Use Uvicorn as the server. Include proper async/await where appropriate.
```

---

## React Frontend

```
Create a React.js frontend application with:

COMPONENTS:
1. App.js - Main component containing:
   - Monaco Editor for C++ code input (default theme: vs-dark)
   - "Analyze Code" button
   - Loading indicator during API call
   - Result display area
   - Error message display

STATE MANAGEMENT:
- code: current editor content
- loading: boolean for API call status
- result: API response data
- error: error message string

FUNCTIONALITY:
- handleAnalyze() function:
  - Send POST request to http://localhost:8000/analyze
  - Show loading state
  - Display explanation or error message
- Monaco Editor configuration:
  - Language: cpp
  - Default code: simple C++ example with error
  - Syntax highlighting enabled
  - Line numbers visible

STYLING:
- Use Tailwind CSS for clean, responsive design
- Color-coded result display (green=success, yellow=error, red=failure)
- Center-aligned layout with max-width container

Include Axios for HTTP requests.
```

---

## Testing

```
Create comprehensive test suites:

1. BACKEND UNIT TESTS (pytest):
   - test_dataset_generator.py: Test example generation for each error type
   - test_preprocessor.py: Test compilation and error extraction
   - test_balancer.py: Test distribution analysis and balancing
   - test_api.py: Test FastAPI endpoints using TestClient

2. BACKEND INTEGRATION TESTS:
   - Test complete pipeline: code submission → compilation → preprocessing → inference → response
   - Test error handling for invalid inputs
   - Test concurrent requests

3. FRONTEND TESTS (React Testing Library):
   - Test component rendering
   - Test button clicks and state updates
   - Mock Axios calls
   - Test error display

4. PERFORMANCE TESTS:
   - Measure model inference latency (target: <2s)
   - Test concurrent API requests (target: 50 concurrent, 95% success rate)
   - Monitor memory usage

Include pytest fixtures, mocking where necessary, and coverage reporting with pytest-cov.
```

---

## Deployment

```
Help me deploy this application:

1. Create Dockerfile for backend:
   - Base image: python:3.10
   - Install dependencies from requirements.txt
   - Install MinGW-w64
   - Copy application code
   - Expose port 8000
   - Run with Uvicorn

2. Create production build for frontend:
   - npm run build
   - Configure environment variables for API endpoint
   - Serve static files

3. Create docker-compose.yml:
   - Backend service
   - Frontend service
   - Network configuration

4. Environment variables setup:
   - API URLs
   - Model paths
   - CORS origins

5. Deployment options:
   - Local deployment instructions
   - Cloud deployment (AWS/Google Cloud/Azure) recommendations
   - Resource requirements (GPU for model, memory, storage)

Include .env.example file and deployment documentation.
```

---

## Usage Tips

### Sequential Development
Start with one prompt at a time, validate each component works, then move to the next:
1. Project setup → Test directory structure
2. Dataset generation → Verify JSON output
3. Preprocessing → Test with sample C++ code
4. Balancing → Check distribution
5. Model training → Monitor loss curves
6. Backend API → Test with curl/Postman
7. Frontend → Test in browser
8. Testing → Run test suites
9. Deployment → Deploy locally first

### Iterative Refinement
After Claude generates code, ask follow-up questions like:
- "Add error handling for X scenario"
- "Optimize this function for performance"
- "Add type hints and docstrings"
- "Write unit tests for this module"
- "Can you explain how this code works?"
- "Add logging statements for debugging"

### Debugging
When errors occur, share the error message with Claude:
```
I'm getting this error when running the backend:

[paste complete error traceback]

How do I fix it?
```

### Code Review
Ask Claude to review generated code:
```
Review this code for:
- Best practices and potential issues
- Security vulnerabilities
- Performance optimizations
- Code readability improvements
- Missing error handling
```

### Documentation
Request documentation:
```
Generate comprehensive documentation for this module including:
- Function/class descriptions
- Parameter explanations
- Return value descriptions
- Usage examples
- Edge cases and limitations
```

### Specific Feature Additions
```
Add the following feature to the existing code:
- [Describe the feature]
- [Specify requirements]
- [Mention integration points]

Ensure backward compatibility with existing functionality.
```

### Performance Optimization
```
The [specific function/module] is running slow. Can you:
1. Identify bottlenecks
2. Suggest optimizations
3. Implement the improvements
4. Add benchmarking code to measure improvements
```

### Error Handling Enhancement
```
Improve error handling in this code by:
- Adding try-except blocks where needed
- Providing meaningful error messages
- Implementing proper cleanup (file handles, connections)
- Adding logging for debugging
- Graceful degradation strategies
```

---

## Additional Prompts for Specific Tasks

### Adding New Error Types
```
Extend the dataset generator to include [new error type]:
- Create generation method following existing pattern
- Add 50-100 diverse examples
- Write explanations with cause, implications, and fixes
- Update error type enumeration
- Add corresponding test cases
```

### Improving Model Explanations
```
The model is generating [specific issue with explanations]. Please:
1. Analyze the training data format
2. Suggest improvements to input/output formatting
3. Recommend LoRA parameter adjustments
4. Propose data augmentation strategies
```

### Adding IDE Integration
```
Create a VS Code extension that:
- Detects C++ compilation errors in the editor
- Sends code to our backend API
- Displays explanations as inline hints
- Integrates with existing error diagnostics
- Provides quick-fix suggestions
```

### Multi-language Support
```
Extend the system to support [Python/Java/JavaScript]:
1. Create language-specific dataset generator
2. Modify preprocessing for [language] compiler
3. Fine-tune separate model or use multi-task learning
4. Update API to accept language parameter
5. Add language selector to frontend
```

### Adding User Feedback Loop
```
Implement a feedback system where:
- Users can rate explanation quality (1-5 stars)
- Users can suggest improvements
- Store feedback in database
- Create analytics dashboard
- Use feedback for model retraining
```

---

## Troubleshooting Common Issues

### Issue: Model Loading Errors
```
I'm getting CUDA out of memory errors when loading the model. How can I:
1. Reduce memory usage
2. Use CPU inference as fallback
3. Implement model quantization
4. Add memory monitoring
```

### Issue: Slow API Response
```
The /analyze endpoint is taking >10 seconds. Help me:
1. Profile the code to find bottlenecks
2. Implement caching for model
3. Add async processing
4. Optimize preprocessing pipeline
```

### Issue: Frontend-Backend Connection
```
The frontend can't connect to the backend. I'm getting CORS errors. Please:
1. Check CORS configuration
2. Verify endpoint URLs
3. Debug network requests
4. Add proper error messages
```

### Issue: Compilation Failures
```
The subprocess compilation is failing with [error]. Help me:
1. Debug the compilation command
2. Check MinGW-w64 installation
3. Handle path issues
4. Add better error messages
```

---

## Best Practices When Using Claude

1. **Be Specific**: Provide clear requirements, constraints, and context
2. **Iterate**: Start simple, then add complexity gradually
3. **Test Frequently**: Validate each component before moving forward
4. **Ask for Explanations**: Request code explanations to understand implementation
5. **Request Documentation**: Always ask for docstrings and comments
6. **Version Control**: Commit working code before requesting major changes
7. **Share Context**: Provide relevant error messages and logs
8. **Validate Outputs**: Review generated code for correctness and security
9. **Ask Questions**: If something is unclear, ask Claude to explain
10. **Incremental Development**: Build and test one feature at a time

---

## Project Checklist

Use this checklist to track progress:

- [ ] Project setup and directory structure
- [ ] Backend dependencies installed (requirements.txt)
- [ ] Frontend dependencies installed (package.json)
- [ ] Dataset generator implemented
- [ ] Dataset generated (800-1200 examples)
- [ ] Preprocessing module implemented
- [ ] Dataset balanced and split (train/val/test)
- [ ] Model training script created
- [ ] CodeLlama fine-tuned with LoRA
- [ ] FastAPI backend implemented
- [ ] React frontend implemented
- [ ] Backend unit tests written
- [ ] Backend integration tests written
- [ ] Frontend tests written
- [ ] Performance tests completed
- [ ] API documentation generated
- [ ] Deployment configuration created
- [ ] Local deployment tested
- [ ] User documentation written
- [ ] Code reviewed and refactored
- [ ] Project ready for production

---

## Conclusion

This document provides all the prompts needed to build the C++ Error Analysis and Explanation System using Claude AI. Follow the prompts sequentially, test each component thoroughly, and iterate based on results. Remember to adapt prompts based on your specific needs and the responses you receive from Claude.

For questions or issues not covered here, provide Claude with:
1. Clear description of the problem
2. Relevant code snippets
3. Error messages or logs
4. What you've already tried
5. Expected vs actual behavior

Happy coding!
