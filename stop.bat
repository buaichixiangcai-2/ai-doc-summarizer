@echo off
chcp 65001 >nul 2>nul

echo.
echo  正在停止所有服务...
echo.

:: 按端口杀进程
for /f "tokens=5" %%a in ('netstat -ano 2^>nul ^| findstr ":8000" ^| findstr "LISTENING"') do (
    echo  停止后端 (PID: %%a)...
    taskkill /F /PID %%a >nul 2>nul
)

for /f "tokens=5" %%a in ('netstat -ano 2^>nul ^| findstr ":5173" ^| findstr "LISTENING"') do (
    echo  停止前端 (PID: %%a)...
    taskkill /F /PID %%a >nul 2>nul
)

echo.
echo  所有服务已停止
echo.
pause
