import apiClient from './api';

// Auth Services
export const authService = {
  register: (email, fullName, password) =>
    apiClient.post('/api/auth/register', { email, full_name: fullName, password }),
  login: (email, password) =>
    apiClient.post('/api/auth/login', { email, password }),
  refreshToken: (refreshToken) =>
    apiClient.post('/api/auth/refresh', { token: refreshToken }),
};

// Calendar Services
export const calendarService = {
  createCalendar: (data) =>
    apiClient.post('/api/calendars', data),
  getCalendars: () =>
    apiClient.get('/api/calendars'),
  getCalendar: (id) =>
    apiClient.get(`/api/calendars/${id}`),
  updateCalendar: (id, data) =>
    apiClient.put(`/api/calendars/${id}`, data),
  deleteCalendar: (id) =>
    apiClient.delete(`/api/calendars/${id}`),
};

// Event Services
export const eventService = {
  createEvent: (calendarId, data) =>
    apiClient.post(`/api/calendars/${calendarId}/events`, data),
  getEvents: (calendarId, startDate, endDate) =>
    apiClient.get(`/api/calendars/${calendarId}/events`, {
      params: { start_date: startDate, end_date: endDate },
    }),
  getAvailableSlots: (calendarId, startDate, endDate, duration = 60) =>
    apiClient.get(`/api/calendars/${calendarId}/events/available-slots`, {
      params: {
        start_date: startDate,
        end_date: endDate,
        duration_minutes: duration,
      },
    }),
  updateEvent: (calendarId, eventId, data) =>
    apiClient.put(`/api/calendars/${calendarId}/events/${eventId}`, data),
  deleteEvent: (calendarId, eventId) =>
    apiClient.delete(`/api/calendars/${calendarId}/events/${eventId}`),
};

// Document Services
export const documentService = {
  uploadDocument: (formData) =>
    apiClient.post('/api/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
  getDocuments: () =>
    apiClient.get('/api/documents'),
  getDocument: (id) =>
    apiClient.get(`/api/documents/${id}`),
  updateDocument: (id, data) =>
    apiClient.put(`/api/documents/${id}`, data),
  deleteDocument: (id) =>
    apiClient.delete(`/api/documents/${id}`),
  shareDocument: (id, data) =>
    apiClient.post(`/api/documents/${id}/share`, data),
  downloadDocument: (id) =>
    apiClient.get(`/api/documents/${id}/download`, { responseType: 'blob' }),
};

// Activity Logs
export const activityService = {
  getActivityLogs: (days = 30, action = null, entityType = null) =>
    apiClient.get('/api/activity-logs', {
      params: { days, action, entity_type: entityType },
    }),
  getActivitySummary: (days = 7) =>
    apiClient.get('/api/activity-logs/summary', { params: { days } }),
  getEntityActivity: (entityId) =>
    apiClient.get(`/api/activity-logs/${entityId}`),
};
