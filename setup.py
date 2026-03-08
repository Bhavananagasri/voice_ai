#!/usr/bin/env python3
"""
Voice AI Agent Setup Script
Downloads and installs all required dependencies
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run command and show progress"""
    print(f"📦 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} completed successfully")
        else:
            print(f"❌ {description} failed: {result.stderr}")
            return False
        return True
    except Exception as e:
        print(f"❌ {description} error: {str(e)}")
        return False

def main():
    print("🚀 Voice AI Agent - Setup & Dependencies Download")
    print("=" * 50)
    
    # Check Python version
    python_version = sys.version_info
    if python_version.major < 3:
        print("❌ Python 3.8+ is required")
        sys.exit(1)
    else:
        print(f"✅ Python {python_version.major}.{python_version.minor} detected")
    
    # Install/upgrade pip
    print("\n📦 Updating pip...")
    run_command([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], "Updating pip")
    
    # Install requirements
    print("\n📦 Installing requirements...")
    if os.path.exists("requirements.txt"):
        run_command([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], "Installing Python packages")
    else:
        print("❌ requirements.txt not found")
        return False
    
    # Check for PyTorch (Whisper dependency)
    print("\n📦 Checking PyTorch (for Whisper)...")
    try:
        import torch
        print(f"✅ PyTorch {torch.__version__} found")
    except ImportError:
        print("📦 Installing PyTorch (CPU version)...")
        run_command([sys.executable, "-m", "pip", "install", "torch", "torchvision", "torchaudio"], "Installing PyTorch")
    
    # Check for Whisper
    print("\n📦 Checking Whisper...")
    try:
        import whisper
        print(f"✅ Whisper {whisper.__version__} found")
    except ImportError:
        print("📦 Installing Whisper...")
        run_command([sys.executable, "-m", "pip", "install", "openai-whisper"], "Installing Whisper")
    
    # Check for additional dependencies
    additional_deps = [
        ("fastapi", "FastAPI web framework"),
        ("uvicorn", "ASGI server"),
        ("websockets", "WebSocket support"),
        ("gtts", "Text-to-speech"),
        ("redis", "Session memory"),
        ("langdetect", "Language detection"),
        ("librosa", "Audio processing"),
        ("soundfile", "Audio file handling"),
        ("numpy", "Numerical computing"),
        ("aiofiles", "Async file operations"),
        ("python-dotenv", "Environment variables")
    ]
    
    print("\n📦 Checking additional dependencies...")
    for package, description in additional_deps:
        try:
            __import__(package)
            print(f"✅ {description} found")
        except ImportError:
            print(f"📦 Installing {description}...")
            run_command([sys.executable, "-m", "pip", "install", package], f"Installing {description}")
    
    print("\n" + "=" * 50)
    print("🎉 Setup Complete!")
    print("📋 Next Steps:")
    print("   1. Run: python backend/main.py")
    print("   2. Open: http://localhost:8000")
    print("   3. Test voice recording")
    print("=" * 50)

if __name__ == "__main__":
    main()
