"""
Setup script for C++ Error Analysis System
Automates initial project setup
"""
import os
import subprocess
import sys
from pathlib import Path

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")

def check_command(command, name):
    """Check if a command exists"""
    try:
        subprocess.run(
            [command, "--version"],
            capture_output=True,
            check=True
        )
        print(f"✓ {name} is installed")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(f"✗ {name} is NOT installed")
        return False

def check_prerequisites():
    """Check all prerequisites"""
    print_header("Checking Prerequisites")

    checks = {
        "Python": ("python", "python"),
        "Node.js": ("node", "node"),
        "npm": ("npm", "npm"),
        "g++": ("g++", "g++ (MinGW-w64)"),
    }

    results = {}
    for key, (cmd, name) in checks.items():
        results[key] = check_command(cmd, name)

    all_present = all(results.values())

    if not all_present:
        print("\n⚠ Missing prerequisites detected!")
        print("\nPlease install missing components:")
        if not results["Python"]:
            print("  - Python 3.10+: https://www.python.org/downloads/")
        if not results["Node.js"] or not results["npm"]:
            print("  - Node.js 18+: https://nodejs.org/")
        if not results["g++"]:
            print("  - MinGW-w64: https://www.mingw-w64.org/")
        print("\nAfter installation, run this script again.")
        return False

    print("\n✓ All prerequisites are installed!")
    return True

def setup_backend():
    """Setup backend environment"""
    print_header("Setting Up Backend")

    backend_dir = Path("backend")

    # Create virtual environment
    print("Creating Python virtual environment...")
    venv_path = backend_dir / "venv"

    if venv_path.exists():
        print("  Virtual environment already exists")
    else:
        try:
            subprocess.run(
                [sys.executable, "-m", "venv", str(venv_path)],
                check=True
            )
            print("  ✓ Virtual environment created")
        except subprocess.CalledProcessError as e:
            print(f"  ✗ Failed to create virtual environment: {e}")
            return False

    # Determine pip path
    if sys.platform == "win32":
        pip_path = venv_path / "Scripts" / "pip.exe"
    else:
        pip_path = venv_path / "bin" / "pip"

    # Install dependencies
    print("Installing Python dependencies...")
    requirements_file = backend_dir / "requirements.txt"

    if not requirements_file.exists():
        print(f"  ✗ requirements.txt not found at {requirements_file}")
        return False

    try:
        subprocess.run(
            [str(pip_path), "install", "-r", str(requirements_file)],
            check=True
        )
        print("  ✓ Python dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"  ✗ Failed to install dependencies: {e}")
        return False

    # Create necessary directories
    print("Creating data and models directories...")
    (backend_dir / "data").mkdir(exist_ok=True)
    (backend_dir / "models").mkdir(exist_ok=True)
    print("  ✓ Directories created")

    return True

def setup_frontend():
    """Setup frontend environment"""
    print_header("Setting Up Frontend")

    frontend_dir = Path("frontend")

    # Install npm dependencies
    print("Installing npm dependencies...")
    package_json = frontend_dir / "package.json"

    if not package_json.exists():
        print(f"  ✗ package.json not found at {package_json}")
        return False

    try:
        subprocess.run(
            ["npm", "install"],
            cwd=str(frontend_dir),
            check=True
        )
        print("  ✓ npm dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"  ✗ Failed to install npm dependencies: {e}")
        return False

    return True

def create_env_file():
    """Create .env file from example"""
    print_header("Creating Environment File")

    env_example = Path(".env.example")
    env_file = Path(".env")

    if env_file.exists():
        print("  .env file already exists")
        return True

    if not env_example.exists():
        print("  ✗ .env.example not found")
        return False

    try:
        with open(env_example, 'r') as src:
            content = src.read()

        with open(env_file, 'w') as dst:
            dst.write(content)

        print("  ✓ .env file created from .env.example")
        print("  → You can customize .env for your environment")
    except Exception as e:
        print(f"  ✗ Failed to create .env file: {e}")
        return False

    return True

def generate_dataset():
    """Generate initial dataset"""
    print_header("Generating Dataset (Optional)")

    response = input("Generate dataset now? This will create 700 examples. (y/n): ")

    if response.lower() != 'y':
        print("  Skipping dataset generation")
        print("  → Run 'python backend/src/dataset_generator.py' later")
        return True

    print("Generating dataset...")
    try:
        subprocess.run(
            [sys.executable, "backend/src/dataset_generator.py"],
            check=True
        )
        print("  ✓ Dataset generated")
    except subprocess.CalledProcessError as e:
        print(f"  ✗ Failed to generate dataset: {e}")
        return False

    return True

def print_next_steps():
    """Print next steps for user"""
    print_header("Setup Complete!")

    print("Next steps:\n")
    print("1. Start the backend:")
    print("   cd backend")
    if sys.platform == "win32":
        print("   venv\\Scripts\\activate")
    else:
        print("   source venv/bin/activate")
    print("   uvicorn src.main:app --reload --host 0.0.0.0 --port 8000\n")

    print("2. Start the frontend (in a new terminal):")
    print("   cd frontend")
    print("   npm start\n")

    print("3. Open your browser:")
    print("   http://localhost:3000\n")

    print("4. Optional - Train the model:")
    print("   cd backend")
    print("   python src/dataset_balancer.py  # Balance dataset")
    print("   python src/train_model.py       # Train (requires GPU)\n")

    print("For more information, see:")
    print("  - README.md for detailed documentation")
    print("  - QUICKSTART.md for quick start guide")
    print("\nHappy coding!")

def main():
    """Main setup function"""
    print_header("C++ Error Analysis System - Setup")

    # Check prerequisites
    if not check_prerequisites():
        sys.exit(1)

    # Setup backend
    if not setup_backend():
        print("\n⚠ Backend setup failed!")
        sys.exit(1)

    # Setup frontend
    if not setup_frontend():
        print("\n⚠ Frontend setup failed!")
        sys.exit(1)

    # Create .env file
    create_env_file()

    # Generate dataset (optional)
    generate_dataset()

    # Print next steps
    print_next_steps()

if __name__ == "__main__":
    main()
