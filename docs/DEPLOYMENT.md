# Calendar & Document AI Suite - Deployment Guide

## Production Deployment

### Prerequisites
- Docker and Docker Compose (optional)
- Production Supabase instance
- Domain name (optional)
- SSL certificate (recommended)

## Option 1: Docker Compose (Recommended)

### Build and Deploy
```bash
# Set environment variables
export SUPABASE_URL=your_production_url
export SUPABASE_KEY=your_production_key
export SECRET_KEY=your_secret_key
export ENCRYPTION_KEY=your_encryption_key

# Build images
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f
```

### Access
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Option 2: Deploy to Cloud

### Backend Deployment (Heroku/Railway/Render)

#### Using Heroku:
```bash
# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Set environment variables
heroku config:set SUPABASE_URL=your_url
heroku config:set SUPABASE_KEY=your_key
heroku config:set SECRET_KEY=your_secret
heroku config:set ENCRYPTION_KEY=your_encryption_key

# Deploy
git push heroku main
```

#### Using Railway:
1. Connect GitHub repository
2. Set environment variables
3. Deploy automatically

### Frontend Deployment (Vercel/Netlify)

#### Using Vercel:
```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel
```

#### Using Netlify:
1. Connect GitHub repository
2. Set build command: `npm run build`
3. Set publish directory: `dist`
4. Set environment variable: `VITE_API_URL`
5. Deploy

## Environment Configuration

### Production .env (Backend)
```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_production_key
SUPABASE_JWT_SECRET=your_jwt_secret
DATABASE_URL=postgresql://user:password@host:5432/db
SECRET_KEY=your_32_char_secret_key
ENCRYPTION_KEY=your_32_char_encryption_key
DEBUG=False
ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
LOG_LEVEL=INFO
ML_MODEL_NAME=facebook/bart-large-cnn
REDIS_URL=redis://redis:6379/0
```

### Production .env (Frontend)
```
VITE_API_URL=https://api.yourdomain.com
```

## Database Setup

### 1. Supabase Production Instance
- Create project in Supabase
- Run SQL schema from docs/DATABASE_SCHEMA.md
- Enable Row Level Security (RLS)
- Set up backups

### 2. Enable RLS Policies
```sql
-- Example RLS policy for users table
ALTER TABLE users ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view their own data"
  ON users FOR SELECT
  USING (auth.uid() = id);
```

## Security Configuration

### 1. HTTPS/SSL
- Use production domain
- Configure SSL certificate (Let's Encrypt free)
- Redirect HTTP to HTTPS

### 2. Firewall Rules
- Whitelist trusted IPs
- Rate limiting on API endpoints
- DDoS protection

### 3. Authentication
- Use strong SECRET_KEY (32+ characters)
- Enable HTTPS for all connections
- Use secure JWT tokens
- Implement token refresh mechanism

### 4. Database Security
- Use strong passwords
- Enable encryption at rest
- Configure backups
- Monitor access logs

## Performance Optimization

### Backend
```python
# Use production ASGI server
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app

# Enable caching
REDIS_URL=redis://redis:6379/0
```

### Frontend
```bash
# Build for production
npm run build

# Serve with compression
serve -s dist -l 3000 -c ./serve.json
```

## Monitoring & Logging

### Application Logging
```python
# Configure logging in production
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
```

### Error Tracking
- Sentry: https://sentry.io
- Error tracking and alerting
- Performance monitoring

### Uptime Monitoring
- StatusPage.io for public status
- Pingdom for uptime monitoring
- AlertManager for notifications

## Backup and Recovery

### Database Backups
```bash
# Automatic Supabase backups (included)
# Manual backup
pg_dump postgresql://user:pass@host/db > backup.sql

# Restore
psql postgresql://user:pass@host/db < backup.sql
```

### File Backups
- Use S3 for file storage
- Set up lifecycle policies
- Cross-region replication

## Scaling Considerations

### Horizontal Scaling
- Use stateless application design
- Load balancer (nginx, HAProxy)
- Multiple backend instances
- Connection pooling

### Vertical Scaling
- Increase server resources
- Optimize database queries
- Implement caching layer
- Use CDN for static assets

## Continuous Deployment

### GitHub Actions
```yaml
name: Deploy

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to production
        run: |
          # Deploy scripts
```

### DockerHub Auto-build
- Push to DockerHub
- Auto-build on Git push
- Deploy with docker-compose

## Health Checks

### Backend Health Endpoint
```bash
curl http://localhost:8000/health
```

### Frontend Health
```bash
curl http://localhost:3000/
```

## Troubleshooting

### 503 Service Unavailable
- Check backend service status
- Verify Supabase connection
- Check database status

### Database Connection Errors
- Verify DATABASE_URL
- Check firewall rules
- Verify credentials

### High Memory Usage
- Check for memory leaks
- Monitor ML model loading
- Implement caching

### Slow Response Times
- Enable database query logging
- Check for N+1 queries
- Implement caching
- Use CDN for static files

## Rollback Procedure

### Backend Rollback
```bash
# Revert to previous version
git revert HEAD
git push heroku main
```

### Database Rollback
```bash
# Restore from backup
pg_restore backup.sql
```

## Post-Deployment Checklist

- [ ] Verify all endpoints working
- [ ] Check HTTPS/SSL certificate
- [ ] Test authentication flow
- [ ] Verify file uploads working
- [ ] Check email notifications
- [ ] Test activity logging
- [ ] Verify backups running
- [ ] Monitor error logs
- [ ] Load test the application
- [ ] Document deployment process
