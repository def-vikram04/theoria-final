@echo off
echo 🔧 Setting up Theoria development environment...

REM Backend setup
echo Setting up backend...
cd "theoria backend"
if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
)

echo Activating virtual environment and installing dependencies...
call venv\Scripts\activate
pip install -r requirements.txt
echo ✅ Backend setup complete

REM Return to root directory
cd ..

REM Frontend setup
echo Setting up frontend...
cd front
if not exist "node_modules" (
    echo Installing Node.js dependencies...
    npm install
)
echo ✅ Frontend setup complete

cd ..

echo 🎉 Development environment ready!
echo.
echo To start development:
echo 1. Backend: cd "theoria backend" ^&^& venv\Scripts\activate ^&^& uvicorn main:app --reload
echo 2. Frontend: cd front ^&^& npm run dev
echo.
echo Or use Docker: deploy.bat
pause