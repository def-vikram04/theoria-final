#!/bin/bash

echo "🔧 Setting up Theoria development environment..."

# Backend setup
echo "Setting up backend..."
cd "theoria backend"
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python -m venv venv
fi

echo "Activating virtual environment and installing dependencies..."
source venv/bin/activate
pip install -r requirements.txt
echo "✅ Backend setup complete"

# Return to root directory
cd ..

# Frontend setup
echo "Setting up frontend..."
cd front
if [ ! -d "node_modules" ]; then
    echo "Installing Node.js dependencies..."
    npm install
fi
echo "✅ Frontend setup complete"

cd ..

echo "🎉 Development environment ready!"
echo ""
echo "To start development:"
echo "1. Backend: cd 'theoria backend' && source venv/bin/activate && uvicorn main:app --reload"
echo "2. Frontend: cd front && npm run dev"
echo ""
echo "Or use Docker: ./deploy.sh"