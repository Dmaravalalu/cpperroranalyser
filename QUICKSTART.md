# Quick Start Guide

This guide will help you get the C++ Error Analysis System up and running quickly.

## Prerequisites Check

Before starting, ensure you have:
- [ ] Python 3.10 or higher (`python --version`)
- [ ] Node.js 18 or higher (`node --version`)
- [ ] MinGW-w64 GCC installed (`g++ --version`)
- [ ] Git installed (`git --version`)

## 5-Minute Setup (Without Model Training)

### Step 1: Install Backend Dependencies
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

### Step 2: Install Frontend Dependencies
```bash
cd ../frontend
npm install
```

### Step 3: Start Backend
```bash
cd ../backend
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Keep this terminal open. Backend is now running at http://localhost:8000

### Step 4: Start Frontend (New Terminal)
```bash
cd frontend
npm start
```

Frontend will open at http://localhost:3000

### Step 5: Test the System
1. Open http://localhost:3000 in your browser
2. The default code with an out-of-bounds error should be visible
3. Click "Analyze Code"
4. You'll see the compiler error (model not yet trained, so placeholder explanation)

## Full Setup (With Model Training)

### Step 1-2: Same as above

### Step 3: Generate Dataset
```bash
cd backend
python src/dataset_generator.py
```
**Output**: Creates `data/cpp_errors_dataset.json` with 700 examples

### Step 4: Balance Dataset
```bash
python src/dataset_balancer.py
```
**Output**: Creates train.json, val.json, test.json

### Step 5: Train Model (Requires GPU)
```bash
python src/train_model.py
```
**Time**: 2-4 hours on GPU
**Output**: Fine-tuned model in `models/fine_tuned_model/`

**Note**: This downloads CodeLlama-7b (~13GB) and requires significant GPU memory.

### Step 6: Start Backend & Frontend
Same as steps 3-4 in Quick Setup above.

## Docker Setup (Easiest)

### Prerequisites
- Docker
- Docker Compose

### Run Everything
```bash
docker-compose up --build
```

**Access**:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000

## Testing Your Installation

### Test Backend API
```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"code": "#include <iostream>\nint main() { return 0; }"}'
```

### Test Frontend
1. Open http://localhost:3000
2. Try this code:
```cpp
#include <iostream>
using namespace std;

int main() {
    int arr[5] = {1, 2, 3, 4, 5};
    cout << arr[10] << endl;  // Error!
    return 0;
}
```
3. Click "Analyze Code"
4. Should show "Out-of-Bounds Access" error

## Common Issues

### "g++ not found"
**Windows**: Install MinGW-w64 from https://www.mingw-w64.org/
**Linux**: `sudo apt install g++`
**Mac**: `xcode-select --install`

### "Port 8000 already in use"
Change port in backend command:
```bash
uvicorn src.main:app --port 8001
```
Update `REACT_APP_API_URL` in frontend.

### "npm install fails"
Try:
```bash
npm cache clean --force
npm install
```

### "Python dependencies fail"
Ensure Python 3.10+:
```bash
python --version
pip install --upgrade pip
pip install -r requirements.txt
```

## Next Steps

1. **Explore the UI**: Try different C++ errors
2. **Read the Documentation**: Check README.md for detailed info
3. **Run Tests**: `pytest tests/` in backend directory
4. **Train Model**: Follow full setup to get AI explanations
5. **Customize**: Modify error types, add new features

## Directory Structure Quick Reference

```
backend/
  src/main.py           → FastAPI server (start here)
  src/dataset_generator.py → Generate training data
  src/train_model.py    → Train the model

frontend/
  src/App.js            → Main React component
  src/App.css           → Styling

Run from project root:
  Backend: cd backend && uvicorn src.main:app --reload
  Frontend: cd frontend && npm start
```

## Support

If you encounter issues:
1. Check this guide's Common Issues section
2. Review README.md troubleshooting
3. Check console/terminal for error messages
4. Ensure all prerequisites are installed

Happy coding!
