# 🚀 One-Click Deployment

Deploy your Theoria Bias Detection System to the cloud in minutes!

## Backend (Railway)
[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/template/theoria-backend)

## Frontend (Vercel)  
[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/your-username/theoria&project-name=theoria-frontend&root-directory=front)

## Alternative: Netlify Frontend
[![Deploy to Netlify](https://www.netlify.com/img/deploy/button.svg)](https://app.netlify.com/start/deploy?repository=https://github.com/your-username/theoria)

---

## Quick Setup After Deployment:

### 1. Get Your Backend URL
After Railway deployment, copy your app URL:
```
https://your-app-name.railway.app
```

### 2. Configure Frontend
In Vercel project settings, add environment variable:
```
VITE_API_URL=https://your-app-name.railway.app
```

### 3. Configure Backend CORS
In Railway project settings, add environment variable:
```
FRONTEND_URL=https://your-vercel-app.vercel.app
ENVIRONMENT=production
```

### 4. Redeploy Both Services
- Vercel: Automatic redeploy on environment variable change
- Railway: Automatic redeploy on environment variable change

## 🎉 Your App is Live!
- Frontend: `https://your-vercel-app.vercel.app`
- Backend: `https://your-railway-app.railway.app`
- API Docs: `https://your-railway-app.railway.app/docs`