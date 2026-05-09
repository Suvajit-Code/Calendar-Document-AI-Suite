# Calendar & Document AI Suite - Database Schema

## Overview
This document describes the database schema for the Calendar & Document AI Suite application using Supabase (PostgreSQL).

## Tables

### Users Table
```sql
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  email VARCHAR UNIQUE NOT NULL,
  full_name VARCHAR NOT NULL,
  hashed_password VARCHAR NOT NULL,
  is_active BOOLEAN DEFAULT true,
  is_verified BOOLEAN DEFAULT false,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Calendars Table
```sql
CREATE TABLE calendars (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID NOT NULL REFERENCES users(id),
  name VARCHAR NOT NULL,
  description TEXT,
  color VARCHAR DEFAULT '#3B82F6',
  is_public BOOLEAN DEFAULT false,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Events Table
```sql
CREATE TABLE events (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  calendar_id UUID NOT NULL REFERENCES calendars(id),
  user_id UUID NOT NULL REFERENCES users(id),
  title VARCHAR NOT NULL,
  description TEXT,
  event_type VARCHAR,
  start_time TIMESTAMP NOT NULL,
  end_time TIMESTAMP NOT NULL,
  location VARCHAR,
  is_all_day BOOLEAN DEFAULT false,
  recurrence_rule VARCHAR,
  recurrence_end TIMESTAMP,
  reminder_minutes INT DEFAULT 15,
  is_recurring BOOLEAN DEFAULT false,
  is_cancelled BOOLEAN DEFAULT false,
  status VARCHAR DEFAULT 'scheduled',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Documents Table
```sql
CREATE TABLE documents (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID NOT NULL REFERENCES users(id),
  title VARCHAR NOT NULL,
  description TEXT,
  file_name VARCHAR NOT NULL,
  file_type VARCHAR NOT NULL,
  file_size INT NOT NULL,
  file_path VARCHAR NOT NULL,
  is_encrypted BOOLEAN DEFAULT true,
  encryption_key VARCHAR,
  summary TEXT,
  key_points TEXT,
  sentiment VARCHAR,
  entities TEXT,
  language VARCHAR DEFAULT 'en',
  is_public BOOLEAN DEFAULT false,
  shared_with TEXT,
  upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  last_accessed TIMESTAMP,
  access_count INT DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Activity Logs Table
```sql
CREATE TABLE activity_logs (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID NOT NULL REFERENCES users(id),
  action VARCHAR NOT NULL,
  entity_type VARCHAR NOT NULL,
  entity_id UUID,
  details TEXT,
  ip_address VARCHAR,
  user_agent VARCHAR,
  status VARCHAR DEFAULT 'success',
  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Shared Files Table
```sql
CREATE TABLE shared_files (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  document_id UUID NOT NULL REFERENCES documents(id),
  shared_by UUID NOT NULL REFERENCES users(id),
  shared_with VARCHAR NOT NULL,
  share_link VARCHAR UNIQUE NOT NULL,
  access_type VARCHAR DEFAULT 'view',
  expiration_date TIMESTAMP,
  password_protected BOOLEAN DEFAULT false,
  password_hash VARCHAR,
  is_active BOOLEAN DEFAULT true,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Indexes

```sql
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_calendars_user_id ON calendars(user_id);
CREATE INDEX idx_events_calendar_id ON events(calendar_id);
CREATE INDEX idx_events_user_id ON events(user_id);
CREATE INDEX idx_events_start_time ON events(start_time);
CREATE INDEX idx_documents_user_id ON documents(user_id);
CREATE INDEX idx_activity_logs_user_id ON activity_logs(user_id);
CREATE INDEX idx_activity_logs_timestamp ON activity_logs(timestamp);
CREATE INDEX idx_shared_files_document_id ON shared_files(document_id);
```

## Row Level Security (RLS)

### Users Table
- Users can only view their own record
- Only admins can view all users

### Calendars Table
- Users can only view/edit their own calendars
- Public calendars can be viewed by anyone

### Events Table
- Users can only view/edit their own events
- Events from public calendars can be viewed by anyone

### Documents Table
- Users can only view/edit their own documents
- Public documents can be viewed by anyone
- Shared documents can be viewed by authorized users

### Activity Logs Table
- Users can only view their own activity logs

### Shared Files Table
- Shared files can be accessed via share link with proper permissions
