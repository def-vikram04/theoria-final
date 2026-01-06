# 🚀 Cloud Deployment Guide - Vercel + Railway

This guide will help you deploy your Theoria Bias Detection System with **Vercel** (frontend) and **Railway** (backend) in under 10 minutes.

## 🎯 One-Click Deployment Links

### Step 1: Deploy Backend on Railway
[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/template/your-template-id)

**Manual Railway Deployment:**
1. Go to [Railway.app](https://railway.app)
2. Click "Start a New Project"
3. Connect your GitHub repository
4. Select "Deploy from GitHub repo"
5. Choose your repository
6. Set root directory to: `theoria backend`
7. Railway will auto-detect Python and deploy

**Environment Variables for Railway:**
```
ENVIRONMENT=production
FRONTEND_URL=https://your-vercel-app.vercel.app
PORT=8000
```

### Step 2: Deploy Frontend on Vercel
[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/your-username/theoria)

**Manual Vercel Deployment:**
1. Go to [Vercel.com](https://vercel.com)
2. Click "New Project"
3. Import your GitHub repository
4. Set these configurations:
   - **Root Directory**: `front`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
   - **Install Command**: `npm install`

**Environment Variables for Vercel:**
```
VITE_API_URL=https://your-railway-app.railway.app
```

## 🔧 Detailed Setup Instructions

### Backend Setup (Railway)

1. **Create Railway Account**
   - Sign up at [railway.app](https://railway.app)
   - Connect your GitHub account

2. **Deploy Backend**
   ```bash
   # Your Railway app will be available at:
   # https://your-app-name.railway.app
   ```

3. **Configure Environment Variables**
   - Go to your Railway project dashboard
   - Click on "Variables" tab
   - Add these variables:
     ```
     ENVIRONMENT=production
     FRONTEND_URL=https://your-vercel-app.vercel.app
     ```

4. **Custom Domain (Optional)**
   - Go to "Settings" → "Domains"
   - Add your custom domain
   - Update DNS records as instructed

### Frontend Setup (Vercel)

1. **Create Vercel Account**
   - Sign up at [vercel.com](https://vercel.com)
   - Connect your GitHub account

2. **Deploy Frontend**
   - Import your repository
   - Vercel will auto-detect it's a React app
   - Set root directory to `front`

3. **Configure Environment Variables**
   - Go to Project Settings → Environment Variables
   - Add:
     ```
     VITE_API_URL=https://your-railway-app.railway.app
     ```

4. **Custom Domain (Optional)**
   - Go to Project Settings → Domains
   - Add your custom domain

## 🔗 Connecting Frontend and Backend

### Update Backend URL
After Railway deployment, update your frontend environment:

1. Copy your Railway app URL (e.g., `https://theoria-backend-production.railway.app`)
2. Go to Vercel project settings
3. Update `VITE_API_URL` environment variable
4. Redeploy frontend

### Update CORS Settings
After Vercel deployment, update your backend CORS:

1. Copy your Vercel app URL (e.g., `https://theoria-frontend.vercel.app`)
2. Go to Railway project settings
3. Update `FRONTEND_URL` environment variable
4. Redeploy backend

## 🎉 Ready-to-Deploy Repository Structure

Your repository should have these files for seamless deployment:

```
theoria/
├── front/                     # Frontend (Vercel)
│   ├── src/
│   ├── package.json
│   ├── .env.production       # VITE_API_URL
│   └── vite.config.js
├── theoria backend/          # Backend (Railway)
│   ├── main.py
│   ├── requirements.txt
│   └── railway.json         # Railway config
├── vercel.json              # Vercel config
└── CLOUD-DEPLOYMENT.md      # This guide
```

## 🚀 One-Command Setup Script

Create this script to automate the process:

```bash
#!/bin/bash
echo "🚀 Setting up Theoria for cloud deployment..."

# Update package.json for Vercel
cd front
npm install

# Create production build to test
npm run build
echo "✅ Frontend build successful"

cd ../theoria\ backend
# Test backend locally
pip install -r requirements.txt
echo "✅ Backend dependencies installed"

echo "🎉 Ready for cloud deployment!"
echo "1. Deploy backend: https://railway.app"
echo "2. Deploy frontend: https://vercel.com"
echo "3. Update environment variables as described above"
```

## 🔍 Testing Your Deployment

### Backend Health Check
```bash
curl https://your-railway-app.railway.app/health
# Should return: {"status": "healthy", "timestamp": "..."}
```

### Frontend Access
```bash
# Visit your Vercel URL
https://your-vercel-app.vercel.app
```

### API Integration Test
1. Go to your frontend URL
2. Navigate to Detection page
3. Enter test text: "The old syllabus is definitely better"
4. Check if results appear correctly

## 🛠️ Troubleshooting

### Common Issues

1. **CORS Errors**
   - Ensure `FRONTEND_URL` is set correctly in Railway
   - Check that Vercel URL is added to CORS origins

2. **API Connection Failed**
   - Verify `VITE_API_URL` in Vercel environment variables
   - Ensure Railway app is running (check logs)

3. **Build Failures**
   - Check build logs in respective platforms
   - Ensure all dependencies are listed correctly

### Debug Commands

**Railway Logs:**
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and view logs
railway login
railway logs
```

**Vercel Logs:**
```bash
# Install Vercel CLI
npm install -g vercel

# Login and view logs
vercel login
vercel logs
```

## 🔒 Security Checklist

- [ ] Environment variables set correctly
- [ ] CORS configured for production domains only
- [ ] No sensitive data in repository
- [ ] HTTPS enabled on both platforms
- [ ] API rate limiting considered

## 📊 Monitoring

### Railway Monitoring
- Built-in metrics dashboard
- Resource usage tracking
- Automatic scaling

### Vercel Analytics
- Built-in web analytics
- Performance monitoring
- Error tracking

## 💰 Cost Estimation

### Railway (Backend)
- **Hobby Plan**: $5/month
- **Pro Plan**: $20/month
- Includes: 512MB RAM, 1GB storage

### Vercel (Frontend)
- **Hobby Plan**: Free
- **Pro Plan**: $20/month
- Includes: Unlimited bandwidth, custom domains

**Total Monthly Cost**: $5-40 depending on usage

## 🎯 Production Optimizations

### Backend Optimizations
- Enable gunicorn with multiple workers
- Add Redis for caching
- Implement rate limiting
- Add request logging

### Frontend Optimizations
- Enable Vercel Analytics
- Configure caching headers
- Optimize bundle size
- Add error boundary

## 🚀 Ready to Deploy?

1. **Fork this repository**
2. **Deploy backend on Railway** using the button above
3. **Deploy frontend on Vercel** using the button above
4. **Update environment variables** as described
5. **Test your application**

Your Theoria Bias Detection System will be live and accessible worldwide! 🌍