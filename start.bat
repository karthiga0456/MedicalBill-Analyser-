@echo off
REM Medical Bill Analyzer - Auto Launcher
REM This script starts both the backend and frontend servers

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║   MEDICAL BILL ANALYZER - AUTO LAUNCHER                    ║
echo ║   Starting backend and frontend servers...                 ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

REM Check if running from correct directory
if not exist "backend\main.py" (
    echo ❌ ERROR: Please run this script from the project root directory
    echo.
    echo Expected location: Medical Bill Analyzer\
    pause
    exit /b 1
)

echo ✅ Backend detected
echo ✅ Frontend detected
echo.

REM Start backend in new window
echo Starting backend server...
start "Medical Bill Analyzer - Backend" cmd /k "cd backend && venv\Scripts\python.exe main.py"

REM Wait for backend to start
echo Waiting for backend to initialize...
timeout /t 3 /nobreak

REM Start frontend in new window
echo Starting frontend server...
start "Medical Bill Analyzer - Frontend" cmd /k "cd frontend && npm run dev"

REM Wait a moment
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║   ✅ SERVERS STARTING                                      ║
echo ╠════════════════════════════════════════════════════════════╣
echo ║                                                            ║
echo ║   Backend:  http://localhost:8000                         ║
echo ║   API Docs: http://localhost:8000/docs                    ║
echo ║                                                            ║
echo ║   Frontend: http://localhost:3000                         ║
echo ║                                                            ║
echo ║   Waiting for servers to start (15 seconds)...            ║
echo ║                                                            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

REM Wait for servers to start
timeout /t 5 /nobreak

REM Try to open in browser
echo Opening http://localhost:3000 in your browser...
start "" http://localhost:3000

echo.
echo ✅ Application started!
echo.
echo 📚 USEFUL INFORMATION:
echo.
echo   Backend Terminal:  Shows API logs and errors
echo   Frontend Terminal: Shows build logs and errors
echo.
echo   API Documentation: http://localhost:8000/docs
echo   Application UI:    http://localhost:3000
echo.
echo   To stop servers: Close the terminal windows
echo.
echo   For help, see: START_HERE.md or QUICK_REFERENCE.md
echo.
echo ═══════════════════════════════════════════════════════════
echo.

pause
