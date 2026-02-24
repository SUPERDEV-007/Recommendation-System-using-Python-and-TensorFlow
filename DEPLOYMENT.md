# Deployment Guide: Render.com (Recommended for Python/Flask)

Since GitHub/Netlify cannot host dynamic Python backends directly (they are for static sites), the industry standard for this type of project is **Render** or **Railway**. Render has a generous free tier.

## 1. Prerequisites
- Push your code to a **GitHub Repository**.

## 2. Deploy to Render (Web Service)
1.  Sign up at [render.com](https://render.com).
2.  Click **New +** -> **Web Service**.
3.  Connect your GitHub repository.
4.  Configure the service:
    - **Name**: `popcorn-recommender`
    - **Runtime**: `Python 3`
    - **Build Command**: `./build.sh` (This installs deps and trains your model!)
    - **Start Command**: `gunicorn app:app`
5.  Click **Create Web Service**.

## Why this works "Production Ready":
- **Gunicorn**: Robust production server (not Flask dev server).
- **Build Script**: Automates model training on deployment.
- **Persistent**: It's a real server, not just a static page.

## Scaling (Optional)
If you need more power, you can upgrade the instance type on Render from "Free" to "Starter".
