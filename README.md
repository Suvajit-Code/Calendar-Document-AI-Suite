# Calendar & Document AI Suite - README

## Overview

**Calendar & Document AI Suite** is a comprehensive full-stack web application that combines:
- **Advanced Calendar Management** - Robust scheduling with recurring events, conflict detection, and meeting time suggestions
- **AI Document Analysis** - Automated summarization, sentiment analysis, entity extraction, and key point identification
- **Enterprise Security** - End-to-end encryption, secure file sharing, and comprehensive activity logging
- **Machine Learning** - Powered by state-of-the-art NLP models

## Features

### ✨ Animation System
- **Cinematic Transitions**: Smooth tab switching using Framer Motion's `AnimatePresence`.
- **Shared Layouts**: Active tab indicators that physically slide between menu items.
- **Staggered Orchestration**: Elements enter the view with timed delays for a premium feel.
- **Spring Physics**: Modals and interaction cards use organic, bouncy motion.
- **Visual Feedback**: Shimmering progress bars and pulsing badges for AI processing.
*See docs/ANIMATIONS.md for technical details.*

### 📅 Calendar Management
- **Advanced Scheduling**
  - Create, edit, and delete events
  - Recurring events with customizable rules
  - Event types (meeting, task, reminder, deadline, personal, work)
  - Attendee management with RSVP tracking
  - Reminder notifications (configurable)
  - All-day events support

- **Smart Scheduling**
  - Automatic conflict detection
  - Find available time slots
  - Suggest best meeting times for multiple participants
  - Recurring event instances generation
  - Business hours support

- **Calendar Organization**
  - Multiple calendars per user
  - Color-coded calendars
  - Public/private calendars
  - Calendar sharing

### 📄 Document Management & AI Analysis
- **Document Upload**
  - Support for PDF, DOCX, TXT files
  - Automatic file type detection
  - File size validation
  - Drag-and-drop upload

- **AI Analysis**
  - **Summarization** - Generate concise summaries of long documents
  - **Sentiment Analysis** - Detect overall sentiment (positive/negative/neutral)
  - **Entity Extraction** - Identify people, locations, organizations, dates
  - **Key Points Extraction** - Automatic highlighting of important sentences
  - Language detection

- **Document Organization**
  - Document metadata (title, description, upload date)
  - Full-text search capability
  - Access tracking (view counts, last accessed date)
  - Document versioning

### 🔒 Security Features
- **End-to-End Encryption**
  - AES-256 encryption for documents
  - Secure encryption key management
  - Encrypted file storage

- **Secure File Sharing**
  - Shareable links with expiration dates
  - Password-protected shares
  - Granular access control (view, download, edit)
  - Audit trail for shared files

- **Authentication & Authorization**
  - JWT-based authentication
  - Refresh token mechanism
  - Secure password hashing (bcrypt)
  - Token expiration and rotation

- **Activity Logging & Auditing**
  - Comprehensive audit trail
  - Track all user actions (login, logout, create, update, delete, download, share)
  - IP address and user agent logging
  - Activity timeline and summary reports
  - Entity-specific activity tracking

### 🤖 Machine Learning
- **NLP Models**
  - Facebook BART for summarization
  - DistilBERT for sentiment analysis
  - Multilingual BERT for entity recognition
  - NLTK for text processing

- **Performance**
  - GPU support for faster inference
  - Model caching and optimization
  - Batch processing capability
  - Fallback to CPU if GPU unavailable

## Tech Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: Supabase (PostgreSQL)
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt via passlib
- **Encryption**: cryptography (Fernet & PBKDF2)
- **NLP/ML**: Hugging Face Transformers, PyTorch
- **Document Processing**: PyPDF2, python-docx
- **API Client**: Supabase Python SDK

### Frontend
- **Framework**: React 18 + Vite
- **Routing**: React Router v6
- **State Management**: Zustand
- **HTTP Client**: Axios
- **UI Components**: Lucide React Icons
- **Styling**: Tailwind CSS
- **Database Client**: Supabase JS SDK
- **File Upload**: React Dropzone
- **Charts**: Recharts
- **Encryption**: CryptoJS

### DevOps & Deployment
- **Backend**: Uvicorn, Gunicorn
- **Frontend**: Vite Build
- **Database**: Supabase (managed PostgreSQL)
- **Authentication**: Supabase Auth + JWT
- **File Storage**: Local filesystem (or S3 compatible)

## Project Structure

```
project/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── auth.py           # Authentication endpoints
│   │   │       ├── calendar.py       # Calendar and event management
│   │   │       ├── documents.py      # Document upload and sharing
│   │   │       └── activity.py       # Activity logging
│   │   ├── core/
│   │   │   ├── config.py             # Configuration management
│   │   │   ├── security.py           # Security utilities (encryption, JWT)
│   │   │   └── database.py           # Supabase client
│   │   ├── ml/
│   │   │   └── document_analyzer.py  # NLP & document analysis
│   │   ├── models/
│   │   │   └── database.py           # SQLAlchemy models
│   │   ├── schemas/
│   │   │   └── schemas.py            # Pydantic validation schemas
│   │   ├── services/
│   │   │   └── calendar_service.py   # Business logic services
│   │   └── main.py                   # FastAPI application entry point
│   ├── requirements.txt              # Python dependencies
│   ├── .env.example                  # Environment variables template
│   └── migrations/                   # Database migrations
│
├── frontend/
│   ├── src/
│   │   ├── components/               # React components
│   │   ├── pages/
│   │   │   ├── Auth.jsx              # Login/Register pages
│   │   │   └── Dashboard.jsx         # Main dashboard
│   │   ├── services/
│   │   │   ├── api.js                # API client configuration
│   │   │   └── services.js           # API service methods
│   │   ├── utils/
│   │   │   ├── store.js              # Zustand stores
│   │   │   └── helpers.js            # Utility functions
│   │   ├── hooks/
│   │   │   └── useCustom.js          # Custom React hooks
│   │   ├── styles/
│   │   │   └── globals.css           # Global styles
│   │   ├── App.jsx                   # Main App component
│   │   └── main.jsx                  # Vite entry point
│   ├── index.html                    # HTML template
│   ├── package.json                  # Node dependencies
│   ├── vite.config.js                # Vite configuration
│   ├── tailwind.config.js            # Tailwind configuration
│   └── postcss.config.js             # PostCSS configuration
│
└── docs/
    ├── DATABASE_SCHEMA.md            # Database schema documentation
    ├── SETUP.md                      # Installation and setup guide
    ├── ANIMATIONS.md                 # Animation system documentation
    └── API_DOCUMENTATION.md          # API endpoints documentation
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/refresh` - Refresh access token

### Calendars
- `POST /api/calendars` - Create calendar
- `GET /api/calendars` - Get all user calendars
- `GET /api/calendars/{id}` - Get specific calendar
- `PUT /api/calendars/{id}` - Update calendar
- `DELETE /api/calendars/{id}` - Delete calendar

### Events
- `POST /api/calendars/{calendar_id}/events` - Create event
- `GET /api/calendars/{calendar_id}/events` - Get events (with date filtering)
- `GET /api/calendars/{calendar_id}/events/available-slots` - Find available slots
- `PUT /api/calendars/{calendar_id}/events/{event_id}` - Update event
- `DELETE /api/calendars/{calendar_id}/events/{event_id}` - Delete event

### Documents
- `POST /api/documents/upload` - Upload and analyze document
- `GET /api/documents` - Get all user documents
- `GET /api/documents/{id}` - Get document details
- `PUT /api/documents/{id}` - Update document
- `DELETE /api/documents/{id}` - Delete document
- `POST /api/documents/{id}/share` - Share document
- `GET /api/documents/{id}/download` - Download document

### Activity Logs
- `GET /api/activity-logs` - Get activity logs (with filtering)
- `GET /api/activity-logs/summary` - Get activity summary
- `GET /api/activity-logs/{entity_id}` - Get entity-specific activity

## Getting Started

### Quick Start
1. Clone the repository
2. Follow setup instructions in [docs/SETUP.md](docs/SETUP.md)
3. Configure environment variables
4. Run backend and frontend
5. Create an account and start using!

### Requirements
- Python 3.10+
- Node.js 16+
- Supabase account (free tier available)
- Git

### Configuration
1. Create Supabase project
2. Get API credentials
3. Update `.env` files
4. Initialize database schema
5. Download ML models (automatic)

## Security Best Practices

1. **Always use HTTPS in production**
2. **Keep JWT secrets secure and rotate regularly**
3. **Enable row-level security (RLS) in Supabase**
4. **Use strong passwords (minimum 8 characters)**
5. **Monitor activity logs regularly**
6. **Update dependencies regularly**
7. **Use environment variables for all secrets**
8. **Enable file scanning for uploaded documents**

## Performance Optimization

- **Frontend**: Code splitting, lazy loading, image optimization
- **Backend**: Database query optimization, caching, connection pooling
- **ML Models**: GPU acceleration, batch processing, model quantization
- **Deployment**: CDN for static assets, database replication

## Scalability

- **Horizontal Scaling**: Stateless API design for easy scaling
- **Database**: Managed Supabase with automatic backups
- **File Storage**: Configurable storage backend
- **Caching**: Redis support for caching (optional)
- **Task Queue**: Celery support for async tasks (optional)

## License

This project is provided as-is for educational and commercial use.

## Support & Contributing

For support:
1. Check documentation
2. Review API documentation
3. Check logs for errors
4. Review database status

## Future Enhancements

- [ ] Real-time collaboration on documents
- [ ] Advanced calendar synchronization (Google Calendar, Outlook)
- [ ] Mobile applications (iOS/Android)
- [ ] Video conferencing integration
- [ ] Advanced ML features (document classification, topic modeling)
- [ ] Multi-language support
- [ ] Advanced reporting and analytics
- [ ] Custom integrations via webhooks
- [ ] API rate limiting and quotas
- [ ] Subscription management

---

**Version**: 1.0.0  
**Last Updated**: May 2026  
**Status**: Production Ready
