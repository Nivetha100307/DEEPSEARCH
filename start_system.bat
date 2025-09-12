@echo off
echo 🚀 Starting KMRL Document Management System with CSV Data Analyst
echo ================================================================

echo.
echo 📦 Checking Python dependencies...
python -c "import pandas, ollama" 2>nul
if %errorlevel% neq 0 (
    echo Installing Python packages...
    pip install -r requirements.txt
)

echo.
echo 🔍 Checking if Ollama is running...
ollama list >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  Ollama is not running. Please:
    echo    1. Download Ollama from https://ollama.ai/
    echo    2. Install and run: ollama serve
    echo    3. Pull the model: ollama pull llama3:8b
    echo.
    echo Starting system anyway (CSV features will show errors until Ollama is running)...
)

echo.
echo 🌐 Starting Node.js server...
echo Open http://localhost:3000 in your browser
echo.
echo Test credentials:
echo - HR Manager: hr.manager@kmrl.gov.in / password123
echo - Finance Analyst: finance.analyst@kmrl.gov.in / password123
echo - System Administrator: admin@kmrl.gov.in / password123
echo.

npm start
