# 🚀 DEPLOY NOW - Step by Step

## ✅ Status: Code is ready, GitHub repository created

## 🎯 STEP 1: Push to GitHub (COMPLETED)
Your code is now on GitHub at: `https://github.com/YOUR-USERNAME/theoria-bias-detector`

---

## 🚀 STEP 2: Deploy Backend on Railway

### Quick Deploy:
1. **Go to**: [railway.app/new](https://railway.app/new)
2. **Sign in** with GitHub
3. **Click**: "Deploy from GitHub repo"
4. **Select**: `theoria-bias-detector`
5. **IMPORTANT**: Set **Root Directory** to: `theoria backend`
6. **Click**: "Deploy"

### Add Environment Variables:
After deployment starts:
1. Go to your project dashboard
2. Click **"Variables"** tab
3. Add these variables:
   ```
   ENVIRONMENT=production
   FRONTEND_URL=https://your-vercel-app.vercel.app
   ```
4. **Save** (Railway will auto-redeploy)

### Get Your Backend URL:
- Copy the URL (e.g., `https://theoria-backend-production.railway.app`)
- **Save this URL** - you'll need it for frontend deployment

---

## 🚀 STEP 3: Deploy Frontend on Vercel

### Quick Deploy:
1. **Go to**: [vercel.com/new](https://vercel.com/new)
2. **Sign in** with GitHub
3. **Click**: "Import" next to your repository
4. **IMPORTANT**: Set **Root Directory** to: `front`
5. **Click**: "Deploy"

### Add Environment Variables:
Before or after deployment:
1. Go to **Project Settings** → **Environment Variables**
2. Add this variable:
   ```
   Name: VITE_API_URL
   Value: https://your-railway-app.railway.app
   ```
3. **Save** and **Redeploy**

### Get Your Frontend URL:
- Copy the URL (e.g., `https://theoria-frontend.vercel.app`)

---

## 🔗 STEP 4: Connect Frontend and Backend

### Update Railway (Backend):
1. Go to Railway project → **Variables**
2. Update `FRONTEND_URL` with your actual Vercel URL:
   ```
   FRONTEND_URL=https://your-actual-vercel-app.vercel.app
   ```
3. **Save** (auto-redeploys)

### Update Vercel (Frontend):
1. Go to Vercel project → **Settings** → **Environment Variables**
2. Update `VITE_API_URL` with your actual Railway URL:
   ```
   VITE_API_URL=https://your-actual-railway-app.railway.app
   ```
3. **Redeploy** from Deployments tab

---

## 🎉 STEP 5: Test Your Live Application

### Your Live URLs:
- **Frontend**: `https://your-vercel-app.vercel.app`
- **Backend API**: `https://your-railway-app.railway.app`
- **API Docs**: `https://your-railway-app.railway.app/docs`

### Test the Integration:
1. **Visit your frontend URL**
2. **Go to Detection page**
3. **Enter test text**: "The old syllabus is definitely better"
4. **Click Send**
5. **Check Results page** for bias analysis

---

## 🚨 If You Need Help:

### Railway Issues:
- Check **Logs** tab for errors
- Ensure **Root Directory** is set to `theoria backend`
- Verify **Environment Variables** are set

### Vercel Issues:
- Check **Functions** tab for build logs
- Ensure **Root Directory** is set to `front`
- Verify **Environment Variables** are set

### CORS Issues:
- Make sure both `FRONTEND_URL` and `VITE_API_URL` are correctly set
- Both services need to redeploy after environment variable changes

---

## ⚡ Quick Commands Reference:

### Test Backend Health:
```bash
curl https://your-railway-app.railway.app/health
```

### Test API:
```bash
curl -X POST https://your-railway-app.railway.app/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "This is definitely the best approach"}'
```

---

## 🎯 Expected Timeline:
- **Railway Deploy**: 2-3 minutes
- **Vercel Deploy**: 1-2 minutes
- **Environment Updates**: 1 minute each
- **Total Time**: ~10 minutes

## 🎉 Success Criteria:
✅ Backend health check returns `{"status": "healthy"}`
✅ Frontend loads without errors
✅ Detection page accepts input and shows results
✅ API documentation accessible at `/docs`

---

**🚀 Ready to deploy? Start with Railway, then Vercel!**