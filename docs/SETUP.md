# Setup and Installation Guide

## Prerequisites
- Python 3.10+
- Node.js 16+
- PostgreSQL (via Supabase)
- Supabase account

## Backend Setup

### 1. Clone and navigate to backend
```bash
cd backend
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
# Edit .env with your Supabase credentials and other settings
```

### 5. Download ML models (first run only)
The ML models will be downloaded automatically on first use. This may take some time.

### 6. Run the server
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## Frontend Setup

### 1. Navigate to frontend directory
```bash
cd frontend
```

### 2. Install dependencies
```bash
npm install
```

### 3. Create environment file
```bash
cat > .env << EOF
VITE_API_URL=http://localhost:8000
EOF
```

### 4. Run development server
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

## Database Setup (Supabase)

### 1. Create Supabase Project
- Go to https://supabase.com
- Create a new project
- Note your Project URL and API Key

### 2. Create Tables
Run the SQL commands from `docs/DATABASE_SCHEMA.md` in the Supabase SQL Editor

### 3. Enable RLS
In Supabase console, enable Row Level Security for all tables

### 4. Update Environment Variables
Update your `.env` file with Supabase credentials:
```
SUPABASE_URL=your_project_url
SUPABASE_KEY=your_project_key
SUPABASE_JWT_SECRET=your_jwt_secret
```

## Running the Application

### Terminal 1: Backend
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
```

### Terminal 2: Frontend
```bash
cd frontend
npm run dev
```

## Testing

### Backend
```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app
```

### Frontend
```bash
# Run tests
npm test
```

## Production Deployment

### Backend (Heroku/Railway/Render)
1. Create Procfile
2. Deploy to your platform
3. Set environment variables
4. Database will use Supabase

### Frontend (Vercel/Netlify)
1. Push to GitHub
2. Connect repository to Vercel/Netlify
3. Set VITE_API_URL environment variable
4. Deploy

## API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Security Considerations

1. **End-to-End Encryption**
   - Documents are encrypted before storage
   - Encryption keys are managed securely

2. **JWT Authentication**
   - Access tokens expire in 30 minutes
   - Refresh tokens expire in 7 days
   - Tokens are stored in secure HTTP-only cookies in production

3. **Activity Logging**
   - All user actions are logged
   - Access logs track document views and downloads
   - Audit trail available for compliance

4. **Password Security**
   - Passwords are hashed using bcrypt
   - Minimum 8 characters required

5. **File Security**
   - File size limits enforced
   - File type validation
   - Secure file sharing with expiring links

## ML Features

### Document Summarization
- Uses BART model for abstractive summarization
- Configurable summary length
- Automatic text extraction from PDFs and DOCX

### Sentiment Analysis
- Analyzes document sentiment (positive/negative/neutral)
- Confidence scores provided
- Aggregated sentiment for long documents

### Named Entity Recognition
- Extracts people, locations, organizations, dates, etc.
- Useful for document categorization and analysis
- Multilingual support

### Key Points Extraction
- Automatically identifies key sentences
- Helpful for quick document overview
- Uses sentence importance scoring

## Troubleshooting

### ML Models not downloading
- Ensure you have sufficient disk space
- Check internet connection
- Models will be cached after first download

### Database connection errors
- Verify Supabase credentials in .env
- Check database is running
- Ensure tables are created

### Frontend API errors
- Verify backend is running on correct port
- Check VITE_API_URL is correct
- Clear browser cache and cookies

### CORS errors
- Verify ALLOWED_ORIGINS in .env includes frontend URL
- Ensure frontend is making requests to correct API URL

## Support

For issues or questions:
1. Check logs for error messages
2. Review API documentation at /docs
3. Check database status in Supabase console
4. Create GitHub issue with error logs and screenshots
