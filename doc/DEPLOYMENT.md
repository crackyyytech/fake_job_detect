# Deployment Guide - Fake Job Detection System

## Deployment Options

This guide covers deploying the Fake Job Detection System to various platforms.

## Option 1: Deploy to Render

### Prerequisites
- GitHub account
- Render account (free tier available)

### Steps

1. Push your code to GitHub:
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/yourusername/fake-job-detector.git
git push -u origin main
```

2. Create `render.yaml`:
```yaml
services:
  - type: web
    name: fake-job-detector
    env: python
    buildCommand: "pip install -r requirements.txt && python -c 'import nltk; nltk.download(\"stopwords\"); nltk.download(\"punkt\"); nltk.download(\"wordnet\")'"
    startCommand: "gunicorn backend.app:app"
    envVars:
      - key: PYTHON_VERSION
        value: 3.9.0
```

3. Go to Render Dashboard
4. Click "New +" → "Web Service"
5. Connect your GitHub repository
6. Render will auto-deploy

### Environment Variables
Set in Render dashboard:
- `FLASK_ENV=production`

## Option 2: Deploy to Railway

### Steps

1. Install Railway CLI:
```bash
npm install -g @railway/cli
```

2. Login to Railway:
```bash
railway login
```

3. Initialize project:
```bash
railway init
```

4. Deploy:
```bash
railway up
```

5. Add domain:
```bash
railway domain
```

## Option 3: Deploy to PythonAnywhere

### Steps

1. Sign up at https://www.pythonanywhere.com

2. Upload your code:
```bash
# Use Git or upload files manually
```

3. Create virtual environment:
```bash
mkvirtualenv --python=/usr/bin/python3.9 myenv
pip install -r requirements.txt
```

4. Configure WSGI file:
```python
import sys
path = '/home/yourusername/fake-job-detector'
if path not in sys.path:
    sys.path.append(path)

from backend.app import app as application
```

5. Reload web app from dashboard

## Option 4: Deploy to Heroku

### Prerequisites
- Heroku account
- Heroku CLI installed

### Steps

1. Create `Procfile`:
```
web: gunicorn backend.app:app
```

2. Create `runtime.txt`:
```
python-3.9.16
```

3. Login to Heroku:
```bash
heroku login
```

4. Create app:
```bash
heroku create fake-job-detector
```

5. Deploy:
```bash
git push heroku main
```

6. Open app:
```bash
heroku open
```

## Option 5: Docker Deployment

### Create Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt'); nltk.download('wordnet')"

COPY . .

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "backend.app:app"]
```

### Create docker-compose.yml

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    volumes:
      - ./database:/app/database
      - ./model:/app/model
    environment:
      - FLASK_ENV=production
```

### Deploy

```bash
docker-compose up -d
```

## Option 6: AWS EC2 Deployment

### Steps

1. Launch EC2 instance (Ubuntu 20.04)

2. SSH into instance:
```bash
ssh -i your-key.pem ubuntu@your-ec2-ip
```

3. Install dependencies:
```bash
sudo apt update
sudo apt install python3-pip python3-venv nginx
```

4. Clone repository:
```bash
git clone https://github.com/yourusername/fake-job-detector.git
cd fake-job-detector
```

5. Setup virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

6. Configure Nginx:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

7. Start application:
```bash
gunicorn --bind 0.0.0.0:5000 backend.app:app --daemon
```

## Environment Variables

Set these environment variables in production:

```bash
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///database/database.db
```

## Pre-Deployment Checklist

- [ ] Model files are trained and included
- [ ] Database is initialized
- [ ] Environment variables are set
- [ ] Debug mode is disabled
- [ ] HTTPS is configured
- [ ] CORS is configured if needed
- [ ] Error logging is enabled
- [ ] Static files are served correctly

## Post-Deployment

1. Test the application:
```bash
curl https://your-app-url.com/api/health
```

2. Monitor logs:
```bash
# Heroku
heroku logs --tail

# Railway
railway logs

# Docker
docker-compose logs -f
```

3. Set up monitoring (optional):
- Sentry for error tracking
- Google Analytics for usage
- Uptime monitoring

## Security Considerations

1. Use HTTPS in production
2. Set strong SECRET_KEY
3. Enable CORS only for trusted domains
4. Rate limit API endpoints
5. Sanitize user inputs
6. Keep dependencies updated

## Performance Optimization

1. Enable caching:
```python
from flask_caching import Cache
cache = Cache(app, config={'CACHE_TYPE': 'simple'})
```

2. Use CDN for static files

3. Enable gzip compression:
```python
from flask_compress import Compress
Compress(app)
```

4. Database optimization:
- Add indexes
- Use connection pooling

## Scaling

For high traffic:

1. Use load balancer
2. Deploy multiple instances
3. Use Redis for caching
4. Use PostgreSQL instead of SQLite
5. Separate static file serving

## Backup

Regular backups:

```bash
# Backup database
cp database/database.db backups/database_$(date +%Y%m%d).db

# Backup model
tar -czf backups/model_$(date +%Y%m%d).tar.gz model/
```

## Monitoring

Set up monitoring:

1. Application health endpoint
2. Error tracking (Sentry)
3. Performance monitoring (New Relic)
4. Uptime monitoring (UptimeRobot)

## Support

For deployment issues:
- Check platform documentation
- Review application logs
- Test locally first
- Verify all files are uploaded

## Cost Estimates

- Render: Free tier available, $7/month for paid
- Railway: $5/month with free trial
- PythonAnywhere: Free tier available, $5/month for paid
- Heroku: $7/month for hobby tier
- AWS EC2: ~$10-20/month for t2.micro

Choose based on your budget and requirements.
