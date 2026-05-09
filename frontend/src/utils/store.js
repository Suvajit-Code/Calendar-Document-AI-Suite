import { create } from 'zustand';

export const useAuthStore = create((set) => ({
  user: null,
  accessToken: null,
  refreshToken: null,
  isLoading: false,
  error: null,

  setUser: (user, accessToken, refreshToken) =>
    set({ user, accessToken, refreshToken }),
  logout: () => set({ user: null, accessToken: null, refreshToken: null }),
  setLoading: (isLoading) => set({ isLoading }),
  setError: (error) => set({ error }),
}));

export const useCalendarStore = create((set, get) => ({
  calendars: [],
  selectedCalendar: null,
  events: [],
  isLoading: false,

  setCalendars: (calendars) => set({ calendars }),
  setSelectedCalendar: (calendar) => set({ selectedCalendar: calendar }),
  setEvents: (events) => set({ events }),
  addEvent: (event) =>
    set({ events: [...get().events, event] }),
  updateEvent: (updatedEvent) =>
    set({
      events: get().events.map((e) =>
        e.id === updatedEvent.id ? updatedEvent : e
      ),
    }),
  removeEvent: (eventId) =>
    set({ events: get().events.filter((e) => e.id !== eventId) }),
  setLoading: (isLoading) => set({ isLoading }),
}));

export const useDocumentStore = create((set, get) => ({
  documents: [],
  selectedDocument: null,
  isLoading: false,
  uploadProgress: 0,

  setDocuments: (documents) => set({ documents }),
  setSelectedDocument: (document) => set({ selectedDocument: document }),
  addDocument: (document) =>
    set({ documents: [...get().documents, document] }),
  updateDocument: (updatedDocument) =>
    set({
      documents: get().documents.map((d) =>
        d.id === updatedDocument.id ? updatedDocument : d
      ),
    }),
  removeDocument: (documentId) =>
    set({ documents: get().documents.filter((d) => d.id !== documentId) }),
  setLoading: (isLoading) => set({ isLoading }),
  setUploadProgress: (progress) => set({ uploadProgress: progress }),
}));
