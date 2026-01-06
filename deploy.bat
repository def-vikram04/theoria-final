@echo off
echo 🚀 Starting Theoria deployment...

REM Stop any existing containers
echo Stopping existing containers...
docker-compose down

REM Build and start services
echo Building and starting services...
docker-compose up --build -d

REM Wait for services to be ready
echo Waiting for services to start...
timeout /t 10 /nobreak > nul

REM Check if services are running
echo Checking service health...
curl -f http://localhost:8000/docs > nul 2>&1
if %errorlevel% == 0 (
    echo ✅ Backend is running at http://localhost:8000
) else (
    echo ❌ Backend failed to start
)

curl -f http://localhost:3000 > nul 2>&1
if %errorlevel% == 0 (
    echo ✅ Frontend is running at http://localhost:3000
) else (
    echo ❌ Frontend failed to start
)

echo 🎉 Deployment complete!
echo Frontend: http://localhost:3000
echo Backend API: http://localhost:8000
echo API Docs: http://localhost:8000/docs
pause