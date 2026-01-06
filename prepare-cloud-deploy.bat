@echo off
echo 🚀 Preparing Theoria for Cloud Deployment...
echo ==========================================

REM Check if git is initialized
if not exist ".git" (
    echo Initializing Git repository...
    git init
    git add .
    git commit -m "Initial commit - Theoria Bias Detection System"
)

REM Test frontend build
echo Testing frontend build...
cd front
if not exist "node_modules" (
    echo Installing frontend dependencies...
    npm install
)

echo Building frontend...
npm run build

if %errorlevel% == 0 (
    echo ✅ Frontend build successful
) else (
    echo ❌ Frontend build failed
    pause
    exit /b 1
)

cd ..

REM Test backend dependencies
echo Testing backend setup...
cd "theoria backend"

echo Checking Python dependencies...
pip install -r requirements.txt --dry-run > nul 2>&1

if %errorlevel% == 0 (
    echo ✅ Backend dependencies valid
) else (
    echo ❌ Backend dependencies check failed
    pause
    exit /b 1
)

cd ..

echo.
echo 🎉 Ready for Cloud Deployment!
echo ==============================
echo.
echo Next Steps:
echo 1. Push your code to GitHub:
echo    git remote add origin https://github.com/your-username/theoria.git
echo    git push -u origin main
echo.
echo 2. Deploy Backend on Railway:
echo    🔗 https://railway.app/new
echo    - Connect GitHub repo
echo    - Set root directory: 'theoria backend'
echo    - Add environment variables:
echo      ENVIRONMENT=production
echo      FRONTEND_URL=https://your-vercel-app.vercel.app
echo.
echo 3. Deploy Frontend on Vercel:
echo    🔗 https://vercel.com/new
echo    - Connect GitHub repo
echo    - Set root directory: 'front'
echo    - Add environment variable:
echo      VITE_API_URL=https://your-railway-app.railway.app
echo.
echo 4. Update URLs after deployment and redeploy both services
echo.
echo 📖 Full guide: See CLOUD-DEPLOYMENT.md
pause