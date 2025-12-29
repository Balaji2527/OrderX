# 🚀 Deploying OrderX to Vercel

This guide will help you deploy your OrderX Flask application to Vercel.

## Prerequisites

- ✅ Node.js installed (for Vercel CLI)
- ✅ Git repository initialized
- ✅ Firebase project created
- ✅ Vercel account created

## Quick Start

### Option 1: Using the Helper Script (Recommended)

Run the PowerShell deployment script:

```powershell
.\deploy-vercel.ps1
```

This script will:
- Check if Vercel CLI is installed
- Validate required files
- Check for sensitive files in Git
- Guide you through the deployment process

### Option 2: Manual Deployment

1. **Install Vercel CLI:**
   ```bash
   npm install -g vercel
   ```

2. **Login to Vercel:**
   ```bash
   vercel login
   ```

3. **Configure Environment Variables:**
   - Go to https://vercel.com/dashboard
   - Select your project → Settings → Environment Variables
   - Add all required variables (see `VERCEL_ENV_SETUP.md`)

4. **Deploy:**
   ```bash
   # Preview deployment
   vercel
   
   # Production deployment
   vercel --prod
   ```

## Important Files Created

| File | Purpose |
|------|---------|
| `vercel.json` | Vercel configuration for Flask app routing |
| `requirements.txt` | Python dependencies (root level) |
| `.vercelignore` | Files to exclude from deployment |
| `VERCEL_ENV_SETUP.md` | Environment variables setup guide |
| `deploy-vercel.ps1` | Automated deployment helper script |

## Environment Variables Required

See `VERCEL_ENV_SETUP.md` for the complete list and setup instructions.

**Essential variables:**
- `SECRET_KEY` - Flask session secret
- `FIREBASE_API_KEY` - Firebase frontend config
- `FIREBASE_AUTH_DOMAIN` - Firebase frontend config
- `FIREBASE_PROJECT_ID` - Firebase project ID
- `FIREBASE_STORAGE_BUCKET` - Firebase storage bucket
- `FIREBASE_MESSAGING_SENDER_ID` - Firebase messaging ID
- `FIREBASE_APP_ID` - Firebase app ID

## Post-Deployment Checklist

After deploying, verify:

- [ ] Homepage loads correctly
- [ ] Static files (CSS, JS, images) load properly
- [ ] Login functionality works
- [ ] Firebase authentication works
- [ ] Product pages display correctly
- [ ] Cart operations work
- [ ] Order placement works
- [ ] Admin/Seller dashboards are accessible

## Troubleshooting

### 404 NOT_FOUND Error

**Cause:** Vercel can't find your Flask app entry point.

**Solution:**
- Verify `vercel.json` exists in project root
- Check that `backend/app.py` exists
- Ensure `app = app` is at the end of `app.py`

### 500 Internal Server Error

**Cause:** Missing environment variables or code errors.

**Solution:**
- Check Vercel deployment logs
- Verify all environment variables are set
- Test locally first: `python backend/app.py`

### Static Files Not Loading

**Cause:** Incorrect static file routing.

**Solution:**
- Verify `vercel.json` has correct static routes
- Check that `frontend/static/` directory exists
- Ensure static files are not in `.vercelignore`

### Firebase Connection Failed

**Cause:** Missing or incorrect Firebase credentials.

**Solution:**
- Verify all Firebase environment variables are set
- Check that credentials are valid
- Test Firebase connection locally first

### Database Not Persisting

**Cause:** Vercel serverless functions are stateless.

**Solution:**
- Migrate from `local_db.json` to Firebase Realtime Database or Firestore
- This is a **critical limitation** of serverless deployments

## Vercel Limitations

⚠️ **Important Constraints:**

| Limitation | Impact | Solution |
|-----------|--------|----------|
| **Stateless functions** | File-based database won't persist | Use Firebase/Firestore |
| **10s timeout (Hobby)** | Long-running requests fail | Optimize code, upgrade plan |
| **Cold starts** | First request is slow | Accept or use paid plan |
| **No persistent storage** | Can't save files to disk | Use Firebase Storage/Vercel Blob |

## Alternative Deployment Options

If Vercel's limitations are too restrictive:

### PythonAnywhere (Recommended for Flask)
- ✅ Free tier available
- ✅ Persistent file storage
- ✅ Better for Flask applications
- ✅ Easy MySQL/PostgreSQL integration
- 🔗 https://www.pythonanywhere.com

### Heroku
- ✅ Free tier (with limitations)
- ✅ PostgreSQL support
- ✅ Good Flask support
- 🔗 https://www.heroku.com

### Railway
- ✅ Modern platform
- ✅ Generous free tier
- ✅ Automatic deployments
- 🔗 https://railway.app

### Render
- ✅ Free tier
- ✅ Auto-deploy from GitHub
- ✅ PostgreSQL support
- 🔗 https://render.com

## Getting Help

If you encounter issues:

1. Check Vercel deployment logs
2. Review `VERCEL_ENV_SETUP.md` for environment setup
3. Test locally first: `python backend/app.py`
4. Check Vercel documentation: https://vercel.com/docs
5. Review Flask deployment guides

## Next Steps After Successful Deployment

1. **Set up custom domain** (optional)
2. **Configure Firebase security rules**
3. **Set up monitoring and analytics**
4. **Implement caching** for better performance
5. **Add CI/CD pipeline** for automated deployments
6. **Migrate to cloud database** (Firebase/Firestore)

---

**Need more help?** See `VERCEL_ENV_SETUP.md` for detailed environment configuration.
