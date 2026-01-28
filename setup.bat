@echo off
REM Medical Bill Analyzer - Windows Setup Script
REM This script sets up all dependencies for the application

echo.
echo ====================================================
echo Medical Bill Analyzer - Setup
echo ====================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/4] Python version:
python --version
echo.

REM Navigate to backend directory
cd /d "%~dp0backend"
if %errorlevel% neq 0 (
    echo ERROR: Could not navigate to backend directory
    pause
    exit /b 1
)

REM Install Python packages
echo [2/4] Installing Python packages from requirements.txt...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install Python packages
    pause
    exit /b 1
)
echo DONE - Python packages installed
echo.

REM Download spaCy model
echo [3/4] Downloading spaCy NLP model (this may take 1-2 minutes)...
python -m spacy download en_core_web_sm
if %errorlevel% neq 0 (
    echo WARNING: Failed to download spaCy model
    echo The system will work with fallback keyword matching, but accuracy may be lower
    echo You can try manually: python -m spacy download en_core_web_sm
    REM Continue anyway, spaCy has fallback
)
echo.

REM Check for Tesseract
echo [4/4] Checking for Tesseract OCR installation...
tesseract --version >nul 2>&1
if %errorlevel% equ 0 (
    echo SUCCESS: Tesseract is installed
    tesseract --version
) else (
    echo WARNING: Tesseract OCR not found
    echo.
    echo Download and install Tesseract from:
    echo https://github.com/UB-Mannheim/tesseract/wiki
    echo.
    echo After installation, run this script again to verify.
    echo.
    echo Alternatively, you can:
    echo - Use Chocolatey: choco install tesseract
    echo - Use Windows Package Manager: winget install UB-Mannheim.TesseractOCR
)
echo.

REM Final verification
echo.
echo ====================================================
echo Setup Summary
echo ====================================================
echo.
echo Verifying all components...
python -c "
import sys
try:
    import fastapi
    print('[✓] FastAPI installed')
except ImportError:
    print('[✗] FastAPI not found')
    sys.exit(1)

try:
    import spacy
    print('[✓] spaCy installed')
    try:
        nlp = spacy.load('en_core_web_sm')
        print('[✓] spaCy NLP model downloaded')
    except:
        print('[!] spaCy model not found (fallback mode will be used)')
except ImportError:
    print('[✗] spaCy not found')
    sys.exit(1)

try:
    import pytesseract
    print('[✓] pytesseract installed')
except ImportError:
    print('[✗] pytesseract not found')
    sys.exit(1)

print('')
print('[✓] All Python packages are ready!')
"

echo.
echo ====================================================
echo Setup Complete!
echo ====================================================
echo.
echo Next steps:
echo 1. Start the backend server:
echo    cd backend
echo    uvicorn main:app --reload
echo.
echo 2. In a new terminal, start the frontend:
echo    cd frontend
echo    npm run dev
echo    (or: pnpm dev)
echo.
echo 3. Open http://localhost:3000 in your browser
echo.
echo For troubleshooting, see: SETUP_GUIDE.md
echo.
pause
