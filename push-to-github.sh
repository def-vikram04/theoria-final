#!/bin/bash

echo "🚀 Pushing Theoria to GitHub..."
echo ""
echo "IMPORTANT: Make sure you've created the GitHub repository first!"
echo "Repository name should be: theoria-bias-detector"
echo ""
read -p "Enter your GitHub username: " username
echo ""
echo "Adding remote origin..."
git remote add origin https://github.com/$username/theoria-bias-detector.git
echo ""
echo "Setting main branch..."
git branch -M main
echo ""
echo "Pushing to GitHub..."
git push -u origin main

if [ $? -eq 0 ]; then
    echo "✅ Successfully pushed to GitHub!"
    echo ""
    echo "🎉 Your repository is now live at:"
    echo "https://github.com/$username/theoria-bias-detector"
    echo ""
    echo "🚀 NEXT: Deploy to cloud platforms"
    echo "1. Backend: https://railway.app/new"
    echo "2. Frontend: https://vercel.com/new"
else
    echo "❌ Push failed. Make sure:"
    echo "1. GitHub repository exists"
    echo "2. You have push permissions"
    echo "3. Repository name is correct"
fi