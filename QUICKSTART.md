# Calendar & Document AI Suite - Quick Start Guide

## 🚀 Quick Start (5 minutes)

### 1. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your Supabase credentials
```

### 2. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Create .env file
echo "VITE_API_URL=http://localhost:8000" > .env
```

### 3. Supabase Setup
1. Go to https://supabase.com
2. Create a new project
3. Get your Project URL and API Key
4. Add to backend/.env

### 4. Run the Application
```bash
# Terminal 1 - Backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# Terminal 2 - Frontend
cd frontend
npm run dev
```

Visit: http://localhost:5173

## 📦 What's Included

✅ **Authentication System**
- User registration and login
- JWT token management
- Secure password hashing

✅ **Calendar Management**
- Create and manage calendars
- Advanced event scheduling
- Recurring events
- Conflict detection
- Available time slot finder

✅ **Document Management**
- File upload and storage
- Encryption support
- File sharing with expiration
- Access tracking

✅ **AI Features**
- Document summarization
- Sentiment analysis
- Entity extraction
- Key points identification

✅ **Security**
- End-to-end encryption
- Activity logging
- Audit trail
- Password protection

✅ **Database**
- PostgreSQL via Supabase
- Scalable and secure
- Row-level security support

## 🔧 Configuration

Edit `backend/.env`:
```
SUPABASE_URL=your_project_url
SUPABASE_KEY=your_project_key
SECRET_KEY=your_secret_key_min_32_chars
ENCRYPTION_KEY=your_encryption_key_32_chars
```

## 📚 Documentation

- [Full Setup Guide](docs/SETUP.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [API Endpoints](http://localhost:8000/docs)

## 🎯 Key Features

1. **Calendar**
   - Multiple calendars
   - Recurring events
   - Attendee management
   - Time slot finder

2. **Documents**
   - Upload PDFs, DOCX, TXT
   - AI summarization
   - Sentiment analysis
   - Entity extraction
   - Secure sharing

3. **Security**
   - AES-256 encryption
   - JWT authentication
   - Activity logging
   - Access control

4. **Dashboard**
   - View all calendars
   - Manage documents
   - Activity history
   - Account settings

## 💡 Example Workflows

### Upload and Analyze Document
1. Click "Upload Document"
2. Select PDF/DOCX/TXT file
3. AI automatically analyzes and extracts:
   - Summary
   - Key points
   - Sentiment
   - Entities

### Create Calendar Event
1. Select calendar
2. Click "New Event"
3. Fill in details (title, time, attendees)
4. System checks for conflicts
5. Event saved with reminder

### Share Document Securely
1. Select document
2. Click "Share"
3. Choose sharing options:
   - Set expiration date
   - Add password protection
   - Choose access level
4. Copy share link

## 🔐 Security Features

- **Encryption**: Documents encrypted with AES-256
- **Authentication**: JWT tokens with refresh mechanism
- **Logging**: All actions logged with timestamps
- **Access Control**: Role-based and user-based permissions
- **Password**: bcrypt hashing with salt

## 📊 Database Tables

- **users** - User accounts
- **calendars** - User calendars
- **events** - Calendar events
- **documents** - Uploaded files
- **activity_logs** - User action audit trail
- **shared_files** - File sharing records

## 🚨 Troubleshooting

### Backend won't start
- Check Python version (3.10+)
- Verify dependencies: `pip list`
- Check .env file exists and has correct credentials

### Frontend won't connect
- Verify backend is running on localhost:8000
- Check VITE_API_URL in .env
- Clear browser cache

### ML models not downloading
- Check disk space (3GB+ required)
- Check internet connection
- Models cache in ~/.cache/huggingface/

## 📞 Support

1. Check logs for error messages
2. Review documentation in /docs
3. Check API docs at /api/docs
4. Verify Supabase dashboard

## 🎓 Learning Resources

- FastAPI: https://fastapi.tiangolo.com
- React: https://react.dev
- Supabase: https://supabase.com/docs
- Transformers: https://huggingface.co/transformers
- Tailwind CSS: https://tailwindcss.com

## 🎉 Next Steps

1. ✅ Set up backend and frontend
2. ✅ Create your first account
3. ✅ Create a calendar
4. ✅ Add your first event
5. ✅ Upload and analyze a document
6. ✅ Share a document
7. ✅ Check activity logs

---

**Happy Coding!** 🚀
