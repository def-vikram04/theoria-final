# Theoria Bias Classifier - Deployment Guide

## Overview
This guide helps you deploy both the React frontend and FastAPI backend as an integrated system.

## Prerequisites
- Docker and Docker Compose installed
- Git (for version control)
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

## Quick Start with Docker

### 1. Deploy Everything
```bash
# On Linux/Mac
./deploy.sh

# On Windows
deploy.bat
```

### 2. Access Your Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Manual Deployment

### Backend Setup
```bash
cd "theoria backend"
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend Setup
```bash
cd front
npm install
npm run build
npm run preview
```

## Production Deployment Options

### Option 1: Cloud Platforms (Recommended)

#### Vercel (Frontend) + Railway/Render (Backend)
1. **Frontend on Vercel**:
   - Connect your GitHub repo
   - Set build command: `npm run build`
   - Set output directory: `dist`
   - Add environment variable: `VITE_API_URL=https://your-backend-url.com`

2. **Backend on Railway/Render**:
   - Connect your GitHub repo
   - Set root directory: `theoria backend`
   - Railway will auto-detect Python and install requirements

#### Netlify (Frontend) + Heroku (Backend)
Similar setup with platform-specific configurations.

### Option 2: VPS/Server Deployment

#### Using Docker Compose (Recommended)
```bash
# Clone your repo
git clone <your-repo-url>
cd <your-repo>

# Deploy
docker-compose up -d --build
```

#### Manual Server Setup
1. **Setup Nginx** (reverse proxy)
2. **Setup PM2** (process manager for Node.js)
3. **Setup systemd** (service management for Python)

## Environment Variables

### Frontend (.env files)
- `VITE_API_URL`: Backend API URL

### Backend
- `CORS_ORIGINS`: Allowed frontend origins
- `PORT`: Server port (default: 8000)

## Monitoring and Logs

### Docker Logs
```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs backend
docker-compose logs frontend

# Follow logs in real-time
docker-compose logs -f
```

### Health Checks
- Backend health: `GET /docs`
- Frontend health: `GET /`

## Troubleshooting

### Common Issues

1. **CORS Errors**
   - Check `allow_origins` in backend `main.py`
   - Ensure frontend URL is allowed

2. **API Connection Failed**
   - Verify `VITE_API_URL` environment variable
   - Check if backend is running on correct port

3. **Docker Build Fails**
   - Check Docker is running
   - Verify Dockerfile syntax
   - Check available disk space

### Debug Commands
```bash
# Check running containers
docker ps

# Check container logs
docker logs <container-name>

# Access container shell
docker exec -it <container-name> /bin/bash

# Rebuild specific service
docker-compose up --build <service-name>
```

## Security Considerations

1. **Environment Variables**: Never commit sensitive data
2. **CORS**: Configure specific origins in production
3. **HTTPS**: Use SSL certificates in production
4. **Rate Limiting**: Implement API rate limiting
5. **Input Validation**: Backend validates all inputs

## Performance Optimization

1. **Frontend**:
   - Enable gzip compression
   - Use CDN for static assets
   - Implement code splitting

2. **Backend**:
   - Use gunicorn with multiple workers
   - Implement caching for analysis results
   - Database for persistent storage

## Scaling

### Horizontal Scaling
- Use load balancers
- Deploy multiple backend instances
- Use container orchestration (Kubernetes)

### Vertical Scaling
- Increase server resources
- Optimize database queries
- Use caching layers (Redis)

## Backup and Recovery

1. **Code**: Version control with Git
2. **Data**: Regular database backups
3. **Configuration**: Document all environment variables
4. **Monitoring**: Set up alerts for downtime

## Support

For issues or questions:
1. Check logs first
2. Review this documentation
3. Check GitHub issues
4. Contact development team