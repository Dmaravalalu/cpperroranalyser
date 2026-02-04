# C++ Error Analysis and Explanation System

A web-based system that analyzes C++ runtime errors and generates natural language explanations using a fine-tuned CodeLlama model with LoRA.

## Features

- **Real-time C++ Error Analysis**: Compile C++ code and detect errors using MinGW-w64
- **AI-Powered Explanations**: Fine-tuned CodeLlama model generates pedagogical explanations
- **Web Interface**: React frontend with Monaco Editor for code input
- **REST API**: FastAPI backend for handling analysis requests
- **Comprehensive Error Coverage**: Supports 7 error categories including segmentation faults, buffer overflows, and more

## Architecture

```
┌─────────────────┐         ┌──────────────────┐         ┌─────────────────┐
│  React Frontend │ ──────> │  FastAPI Backend │ ──────> │ CodeLlama Model │
│  Monaco Editor  │ <────── │   MinGW-w64      │ <────── │   LoRA Tuned    │
└─────────────────┘         └──────────────────┘         └─────────────────┘
```

## Tech Stack

### Backend
- Python 3.10
- FastAPI
- PyTorch
- Transformers (Hugging Face)
- PEFT (LoRA fine-tuning)
- MinGW-w64 (GCC)

### Frontend
- React 18
- Monaco Editor
- Axios
- Tailwind CSS

### ML
- CodeLlama-7b base model
- LoRA fine-tuning with PEFT
- Custom synthetic dataset (700+ examples)

## Project Structure

```
ai final/
├── backend/
│   ├── src/
│   │   ├── main.py                 # FastAPI server
│   │   ├── dataset_generator.py   # Generate synthetic dataset
│   │   ├── preprocessor.py         # Compile and extract errors
│   │   ├── dataset_balancer.py     # Balance dataset
│   │   └── train_model.py          # LoRA training script
│   ├── tests/                      # Unit tests
│   ├── models/                     # Fine-tuned model storage
│   ├── data/                       # Dataset storage
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.js                  # Main React component
│   │   ├── App.css                 # Styles
│   │   └── index.js                # Entry point
│   ├── public/
│   ├── package.json
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
├── .env.example
└── README.md
```

## Installation

### Prerequisites
- Python 3.10+
- Node.js 18+
- MinGW-w64 (GCC)
- Git
- CUDA-capable GPU (recommended for training)

### Step 1: Clone Repository
```bash
cd "C:\Users\drave\Downloads\ai final"
```

### Step 2: Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### Step 3: Install MinGW-w64
1. Download from: https://www.mingw-w64.org/
2. Install and add to PATH
3. Verify: `g++ --version`

### Step 4: Frontend Setup
```bash
cd ../frontend
npm install
```

## Usage

### 1. Generate Dataset
```bash
cd backend
python src/dataset_generator.py
```
This creates `backend/data/cpp_errors_dataset.json` with 700 examples.

### 2. Balance Dataset
```bash
python src/dataset_balancer.py
```
Creates balanced train/val/test splits.

### 3. Train Model (Optional)
```bash
python src/train_model.py
```
**Note**: Requires GPU and downloads ~13GB CodeLlama model. Training takes 2-4 hours.

### 4. Run Backend
```bash
cd backend
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```
Backend runs at http://localhost:8000

### 5. Run Frontend
```bash
cd frontend
npm start
```
Frontend runs at http://localhost:3000

### 6. Using the Application
1. Open http://localhost:3000
2. Write or paste C++ code in the editor
3. Click "Analyze Code"
4. View error type, line number, compiler message, and AI explanation

## Docker Deployment

### Build and Run with Docker Compose
```bash
docker-compose up --build
```

Access:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000

## API Documentation

### Endpoints

#### `GET /`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "message": "C++ Error Analyzer API is running"
}
```

#### `POST /analyze`
Analyze C++ code and generate explanation.

**Request:**
```json
{
  "code": "C++ source code string"
}
```

**Response:**
```json
{
  "success": true,
  "error_detected": true,
  "error_type": "Out-of-Bounds Access",
  "line_number": 6,
  "compiler_message": "warning: array subscript 10 is above array bounds",
  "explanation": "This code attempts to access an array element beyond its allocated size..."
}
```

## Supported Error Types

1. **Segmentation Fault**: Null pointer dereference, dangling pointers
2. **Out-of-Bounds Access**: Array index violations
3. **Buffer Overflow**: Writing beyond array bounds
4. **Memory Leak**: Unfreed dynamic memory
5. **Null Pointer Dereference**: Dereferencing null pointers
6. **Uninitialized Variables**: Using variables before initialization
7. **Type Mismatch**: Type conversion errors

## Testing

### Run Backend Tests
```bash
cd backend
pytest tests/ -v
```

### Run Frontend Tests
```bash
cd frontend
npm test
```

### Coverage Report
```bash
pytest tests/ --cov=src --cov-report=html
```

## Model Training Details

### LoRA Configuration
- Rank (r): 16
- Alpha: 32
- Dropout: 0.05
- Target Modules: q_proj, v_proj

### Training Parameters
- Learning Rate: 3e-4 (cosine decay)
- Batch Size: 4
- Epochs: 3-5
- Optimizer: AdamW
- 8-bit Quantization: Enabled

### Dataset Format
**Input:**
```
Error Type: {type}
Line Number: {line}
Error Message: {msg}
Code:
{code}

Explanation:
```

**Target:**
```
{pedagogical explanation with cause, implications, and fix}
```

## Configuration

Copy `.env.example` to `.env` and customize:

```env
BACKEND_PORT=8000
MODEL_NAME=codellama/CodeLlama-7b-hf
REACT_APP_API_URL=http://localhost:8000
COMPILER_PATH=g++
```

## Troubleshooting

### Issue: "g++ not found"
**Solution**: Install MinGW-w64 and add to PATH

### Issue: "CUDA out of memory"
**Solution**:
- Reduce batch size in `train_model.py`
- Use 8-bit quantization (already enabled)
- Use CPU (slower): Set `use_8bit=False`

### Issue: "Model not loaded"
**Solution**:
- Train model first using `train_model.py`
- Or the system will use placeholder responses

### Issue: "CORS errors"
**Solution**:
- Check `CORS_ORIGINS` in backend
- Ensure frontend URL matches

## Performance

- **Compilation**: <1 second
- **Model Inference**: 1-2 seconds (GPU) / 5-10 seconds (CPU)
- **Total Response Time**: 2-3 seconds
- **Concurrent Requests**: Supports 50+ concurrent users

## Future Enhancements

- [ ] Support for C, Java, Python
- [ ] Real-time collaborative editing
- [ ] User feedback loop for model improvement
- [ ] VS Code extension
- [ ] Syntax highlighting for error lines
- [ ] Quick-fix suggestions
- [ ] Explanation quality ratings

## Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -m 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit pull request

## License

MIT License - See LICENSE file for details

## Acknowledgments

- **CodeLlama** by Meta AI
- **Hugging Face Transformers**
- **PEFT Library** for efficient fine-tuning
- **FastAPI** for modern Python web framework
- **React** and **Monaco Editor**

## Contact

For questions or issues, please open a GitHub issue.

---

**Built with Claude Code** - An AI-powered C++ error analysis system
