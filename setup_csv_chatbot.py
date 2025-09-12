#!/usr/bin/env python3
"""
Setup script for CSV Chatbot integration
This script installs required Python packages and checks Ollama installation
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required Python packages"""
    print("📦 Installing Python requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Python packages installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing packages: {e}")
        return False

def check_ollama():
    """Check if Ollama is installed and running"""
    print("\n🔍 Checking Ollama installation...")
    try:
        # Try to import ollama
        import ollama
        print("✅ Ollama Python package is available")
        
        # Try to list models
        models = ollama.list()
        print(f"✅ Ollama is running. Found {len(models.get('models', []))} models")
        
        # Check if llama3:8b is available
        model_names = [model['name'] for model in models.get('models', [])]
        if any('llama3' in name for name in model_names):
            print("✅ Llama3 model found")
        else:
            print("⚠️  Llama3 model not found. You may need to pull it:")
            print("   Run: ollama pull llama3:8b")
        
        return True
    except ImportError:
        print("❌ Ollama Python package not found")
        return False
    except Exception as e:
        print(f"❌ Error checking Ollama: {e}")
        print("   Make sure Ollama is installed and running")
        print("   Download from: https://ollama.ai/")
        return False

def test_csv_service():
    """Test the CSV chatbot service"""
    print("\n🧪 Testing CSV chatbot service...")
    try:
        import json
        import pandas as pd
        from io import StringIO
        
        # Test data
        test_csv = "Name,Department,Score\nJohn,IT,85\nJane,HR,92\nBob,IT,78"
        
        # Test the service
        result = subprocess.run([
            sys.executable, "csv_chatbot_service.py"
        ], input=json.dumps({
            "action": "analyze",
            "csv_data": test_csv
        }), text=True, capture_output=True)
        
        if result.returncode == 0:
            response = json.loads(result.stdout)
            if response.get('success'):
                print("✅ CSV chatbot service is working!")
                return True
            else:
                print(f"❌ Service error: {response.get('error')}")
                return False
        else:
            print(f"❌ Service failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error testing service: {e}")
        return False

def main():
    print("🚀 Setting up CSV Chatbot for KMRL Document Management System")
    print("=" * 60)
    
    # Install requirements
    if not install_requirements():
        print("\n❌ Setup failed at package installation")
        return False
    
    # Check Ollama
    if not check_ollama():
        print("\n⚠️  Ollama setup incomplete, but you can still use the system")
        print("   The CSV chatbot will show an error until Ollama is properly configured")
    
    # Test service
    if not test_csv_service():
        print("\n⚠️  CSV service test failed, but setup is complete")
        print("   You may need to install Ollama and pull the llama3:8b model")
    
    print("\n" + "=" * 60)
    print("🎉 Setup complete!")
    print("\n📋 Next steps:")
    print("1. Make sure Ollama is installed: https://ollama.ai/")
    print("2. Pull the Llama3 model: ollama pull llama3:8b")
    print("3. Start the Node.js server: npm start")
    print("4. Open http://localhost:3000 and login")
    print("5. Navigate to 'CSV Data Analyst' in the sidebar")
    print("6. Upload a CSV file and start asking questions!")
    
    return True

if __name__ == "__main__":
    main()
