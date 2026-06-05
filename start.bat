@echo off

echo.
echo  ==========================================
echo     AI Doc Summarizer - Starting...
echo  ==========================================
echo.

:: Clean old processes
echo  [0/4] Cleaning old processes...
for /f "tokens=5" %%a in ('netstat -ano 2^>nul ^| findstr ":8000" ^| findstr "LISTENING"') do taskkill /F /PID %%a >nul 2>nul
for /f "tokens=5" %%a in ('netstat -ano 2^>nul ^| findstr ":5173" ^| findstr "LISTENING"') do taskkill /F /PID %%a >nul 2>nul
echo  [OK] Done
echo.

:: Check MySQL
echo  [1/4] Checking MySQL...
netstat -an 2>nul | findstr "3306" >nul 2>nul
if %errorlevel% neq 0 (
    echo  [X] MySQL is not running!
    echo      Please start MySQL first.
    pause
    exit /b 1
)
echo  [OK] MySQL is running
echo.

:: Check Redis
echo  [2/4] Checking Redis...
netstat -an 2>nul | findstr "6379" >nul 2>nul
if %errorlevel% neq 0 (
    echo  [X] Redis is not running!
    echo      Please start Redis first.
    pause
    exit /b 1
)
echo  [OK] Redis is running
echo.

:: Check Database
echo  [3/4] Checking database...
mysql -u root -p123456 -e "USE ai_doc_summarizer" >nul 2>nul
if %errorlevel% neq 0 (
    echo  Database not found, creating...
    mysql -u root -p123456 < "%~dp0init.sql" >nul 2>nul
    if %errorlevel% neq 0 (
        echo  [X] Database creation failed!
        pause
        exit /b 1
    )
    echo  [OK] Database created
) else (
    echo  [OK] Database exists
)
echo.

:: Start services
echo  [4/4] Starting services...
echo.
echo  ------------------------------------------
echo   Backend:  http://127.0.0.1:8000
echo   Frontend: http://localhost:5173
echo   API Docs: http://127.0.0.1:8000/docs
echo  ------------------------------------------
echo.

:: Start backend
echo  Starting backend...
start "AI-Backend" cmd /k "cd /d %~dp0backend && py -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

echo  Waiting for backend...
timeout /t 5 /nobreak >nul

:: Start frontend
echo  Starting frontend...
start "AI-Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo  Waiting for frontend...
timeout /t 6 /nobreak >nul

:: Open browser
echo  Opening browser...
start "" "http://localhost:5173"

echo.
echo  ==========================================
echo   All services started!
echo  ==========================================
echo.
echo   Admin:    admin / admin123456
echo   Test:     demo  / demo123456
echo.
echo   Close AI-Backend and AI-Frontend windows to stop.
echo  ==========================================
echo.
pause
