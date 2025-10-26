# Vercel Deployment Guide

## ⚠️ IMPORTANT: Read This First!

Vercel **does NOT support SQLite** because it's a serverless platform with no persistent file storage.

## Two Options:

### Option A: Use Render.com Instead (Recommended - Takes 5 minutes)
See DEPLOYMENT.md file for instructions.

### Option B: Modify for Vercel (Requires Database Migration)

If you insist on Vercel, you need to:

1. **Replace SQLite with PostgreSQL (Supabase Free Tier)**

2. **Install Required Packages:**
   ```bash
   pip install psycopg2-binary
   ```

3. **Update requirements.txt:**
   Add: `psycopg2-binary==2.9.9`

4. **Deploy to Vercel:**
   ```bash
   # Install Vercel CLI
   npm i -g vercel
   
   # Login to Vercel
   vercel login
   
   # Deploy
   vercel
   ```

## 🎯 Recommendation

**Don't use Vercel for this project.** Use Render.com instead because:
- No code changes needed
- Free tier available
- SQLite works perfectly
- Deployment takes 5 minutes

## Quick Render Deployment

1. Push code to GitHub
2. Go to https://render.com
3. Connect GitHub repo
4. Click Deploy
5. Done! ✅

Your app will be live at: `https://your-app.onrender.com`
