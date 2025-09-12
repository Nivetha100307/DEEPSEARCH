#!/usr/bin/env python3
"""
Test script to check if Ollama is working
"""

import subprocess
import sys

def test_ollama_installation():
    """Test if Ollama is installed and working"""
    print("🔍 Testing Ollama installation...")
    
    try:
        # Test if ollama command exists
        result = subprocess.run(['ollama', '--version'], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print(f"✅ Ollama is installed: {result.stdout.strip()}")
            return True
        else:
            print(f"❌ Ollama command failed: {result.stderr}")
            return False
            
    except FileNotFoundError:
        print("❌ Ollama is not installed or not in PATH")
        print("📥 Please download and install from: https://ollama.ai/")
        return False
    except subprocess.TimeoutExpired:
        print("❌ Ollama command timed out")
        return False
    except Exception as e:
        print(f"❌ Error testing Ollama: {e}")
        return False

def test_ollama_service():
    """Test if Ollama service is running"""
    print("\n🔍 Testing Ollama service...")
    
    try:
        import ollama
        
        # Try to list models
        models = ollama.list()
        print(f"✅ Ollama service is running. Found {len(models.get('models', []))} models")
        
        # Check if llama3 is available
        model_names = [model['name'] for model in models.get('models', [])]
        if any('llama3' in name for name in model_names):
            print("✅ Llama3 model is available")
        else:
            print("⚠️  Llama3 model not found. You may need to pull it:")
            print("   Run: ollama pull llama3:8b")
        
        return True
        
    except ImportError:
        print("❌ Ollama Python package not installed")
        print("   Run: pip install ollama")
        return False
    except Exception as e:
        print(f"❌ Ollama service error: {e}")
        print("   Make sure Ollama is running: ollama serve")
        return False

def main():
    print("🚀 Ollama Installation Test")
    print("=" * 40)
    
    # Test installation
    installed = test_ollama_installation()
    
    if installed:
        # Test service
        service_running = test_ollama_service()
        
        if service_running:
            print("\n🎉 Ollama is ready to use!")
            print("\n📋 Next steps:")
            print("1. Start the KMRL system: npm start")
            print("2. Open http://localhost:3000")
            print("3. Login and use CSV Data Analyst")
        else:
            print("\n⚠️  Ollama is installed but service is not running")
            print("   Start Ollama service: ollama serve")
    else:
        print("\n❌ Please install Ollama first")
        print("   Download from: https://ollama.ai/")

if __name__ == "__main__":
    main()
