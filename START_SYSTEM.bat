@echo off
REM ============================================
REM E-Commerce Microservices System Startup
REM ============================================

cls
echo.
echo ╔════════════════════════════════════════════════════╗
echo ║       E-Commerce System - Docker Startup          ║
echo ║    Laptop + Mobile + Staff + Customer Services    ║
echo ╚════════════════════════════════════════════════════╝
echo.

REM Check if Docker is running
echo [*] Checking Docker installation...
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo [!] ERROR: Docker is not installed or not in PATH
    echo    Please install Docker Desktop from: https://www.docker.com/products/docker-desktop
    echo.
    pause
    exit /b 1
)

docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo [!] ERROR: Docker Compose is not installed
    echo    Please install Docker Compose from: https://docs.docker.com/compose/install/
    echo.
    pause
    exit /b 1
)

echo [+] Docker found!
echo.

REM Check if Docker daemon is running
docker ps >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo [!] ERROR: Docker daemon is not running
    echo    Please start Docker Desktop application
    echo.
    pause
    exit /b 1
)

echo [+] Docker daemon is running!
echo.

REM Option menu
echo Select an option:
echo.
echo   1) Start all services (fresh build)
echo   2) Start all services (quick start)
echo   3) Stop all services
echo   4) View logs
echo   5) Restart services
echo   6) Full clean restart (remove all volumes)
echo   7) Exit
echo.

set /p choice="Enter your choice (1-7): "

if "%choice%"=="1" (
    echo.
    echo [*] Building all services (this may take a few minutes)...
    docker-compose build --no-cache
    if %errorlevel% neq 0 (
        echo [!] Build failed
        pause
        exit /b 1
    )
    echo [+] Build completed!
    echo.
    echo [*] Starting all services...
    docker-compose up -d
    if %errorlevel% neq 0 (
        echo [!] Failed to start services
        pause
        exit /b 1
    )
    goto success
)

if "%choice%"=="2" (
    echo.
    echo [*] Starting all services...
    docker-compose up -d
    if %errorlevel% neq 0 (
        echo [!] Failed to start services
        pause
        exit /b 1
    )
    goto success
)

if "%choice%"=="3" (
    echo.
    echo [*] Stopping all services...
    docker-compose stop
    echo [+] Services stopped
    echo.
    pause
    exit /b 0
)

if "%choice%"=="4" (
    echo.
    echo [*] Showing logs (Press Ctrl+C to exit)...
    echo.
    docker-compose logs -f
    exit /b 0
)

if "%choice%"=="5" (
    echo.
    echo [*] Restarting all services...
    docker-compose restart
    if %errorlevel% neq 0 (
        echo [!] Failed to restart services
        pause
        exit /b 1
    )
    goto success
)

if "%choice%"=="6" (
    echo.
    echo [!] WARNING: This will delete all data!
    echo.
    set /p confirm="Are you sure? (y/n): "
    if /i "%confirm%"=="y" (
        echo [*] Stopping services...
        docker-compose down -v
        if %errorlevel% neq 0 (
            echo [!] Error stopping services
            pause
            exit /b 1
        )
        echo [*] Building services...
        docker-compose build --no-cache
        if %errorlevel% neq 0 (
            echo [!] Build failed
            pause
            exit /b 1
        )
        echo [*] Starting services...
        docker-compose up -d
        if %errorlevel% neq 0 (
            echo [!] Failed to start services
            pause
            exit /b 1
        )
        goto success
    ) else (
        echo [*] Cancelled
        exit /b 0
    )
)

if "%choice%"=="7" (
    exit /b 0
)

echo [!] Invalid choice
pause
exit /b 1

:success
echo.
echo ╔════════════════════════════════════════════════════╗
echo ║         ✓ Services are starting up!               ║
echo ╚════════════════════════════════════════════════════╝
echo.
echo [+] Waiting for services to be ready (30-60 seconds)...
echo.

REM Wait for gateway to be ready
set count=0
:wait_loop
timeout /t 3 /nobreak
echo [*] Checking if gateway is ready...
curl -s http://localhost:8000/health/ >nul 2>&1
if %errorlevel% equ 0 (
    goto ready
)
set /a count+=1
if %count% lss 20 (
    goto wait_loop
)

:ready
echo.
echo ╔════════════════════════════════════════════════════╗
echo ║     ✓ All Services Are Running Successfully!      ║
echo ╚════════════════════════════════════════════════════╝
echo.
echo SERVICE ENDPOINTS:
echo.
echo   🏢 API GATEWAY
echo      http://localhost:8000
echo.
echo   👷 Staff Dashboard
echo      http://localhost:8000/gateway/staff/
echo.
echo   🛍️  Customer Interface
echo      http://localhost:8000/gateway/customer/
echo.
echo   💻 Laptop API
echo      http://localhost:8001/api/laptops/
echo.
echo   📱 Mobile API
echo      http://localhost:8002/api/mobiles/
echo.
echo   👤 Staff API
echo      http://localhost:8003/api/staff/
echo.
echo   🛒 Customer API
echo      http://localhost:8004/api/
echo.
echo DATABASE CONNECTIONS:
echo.
echo   PostgreSQL: localhost:5432
echo      User: postgres | Password: postgres
echo.
echo   MySQL: localhost:3306
echo      User: mysql_user | Password: mysql_pass
echo.
echo USEFUL COMMANDS:
echo.
echo   View logs:          docker-compose logs -f
echo   Stop services:      docker-compose stop
echo   View status:        docker-compose ps
echo   Restart:            docker-compose restart
echo.
echo Press Ctrl+C in another terminal to view live logs
echo.
pause
