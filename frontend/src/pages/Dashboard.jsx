import React, { useState, useEffect } from 'react';
import {
  Activity,
  ArrowRight,
  Calendar,
  ChevronRight,
  FileText,
  LayoutDashboard,
  LogOut,
  Menu,
  Settings,
  ShieldCheck,
  Sparkles,
  Trash2,
  Upload,
  X,
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { Spinner } from '../components/Common';
import { SentimentChart } from '../components/Charts';
import { CreateEventModal, ViewSlotsModal, SmartSchedulerModal } from '../components/CalendarModals';
import { UploadDocumentModal } from '../components/DocumentModals';
import { useAuthStore } from '../utils/store';
import { supabase } from '../utils/supabase';
import { useNavigate } from 'react-router-dom';
import { calendarService, documentService, activityService } from '../services/services';
import '../styles/globals.css';

const tabs = [
  {
    id: 'calendar',
    label: 'Calendar',
    icon: Calendar,
    title: 'Calendar Management',
    subtitle: 'Plan meetings, manage availability, and keep the week organized.',
  },
  {
    id: 'documents',
    label: 'Documents',
    icon: FileText,
    title: 'Documents & AI Analysis',
    subtitle: 'Upload files, summarize content, and extract insights quickly.',
  },
  {
    id: 'settings',
    label: 'Settings',
    icon: Settings,
    title: 'Settings',
    subtitle: 'Review your account, security, and app preferences.',
  },
];

const dashboardHighlights = [
  {
    label: 'Secure workspace',
    value: 'Encrypted',
    icon: ShieldCheck,
  },
  {
    label: 'AI tools',
    value: 'Ready',
    icon: Sparkles,
  },
  {
    label: 'Productivity',
    value: 'Focused',
    icon: Activity,
  },
];

const calendarCards = [
  {
    title: 'Today',
    copy: 'See meetings, reminders, and tasks in one place.',
    action: 'Review schedule',
  },
  {
    title: 'Availability',
    copy: 'Check open time slots before creating the next event.',
    action: 'View slots',
  },
  {
    title: 'Events',
    copy: 'Create and manage events with date, time, and recurrence.',
    action: 'Create event',
  },
];

const documentCards = [
  {
    title: 'Upload',
    copy: 'Drag in PDFs, DOCX files, or text documents for analysis.',
    action: 'Upload file',
  },
  {
    title: 'AI summary',
    copy: 'Generate concise summaries and highlight key points fast.',
    action: 'Analyze now',
  },
  {
    title: 'Sharing',
    copy: 'Manage secure access and sharing controls from one view.',
    action: 'Share document',
  },
];

const settingCards = [
  {
    title: 'Profile',
    copy: 'Update your name, email, and account details.',
    action: 'Edit profile',
  },
  {
    title: 'Security',
    copy: 'Password hashing, token auth, and encrypted storage are enabled.',
    action: 'Review security',
  },
  {
    title: 'Preferences',
    copy: 'Adjust app behavior and notification defaults.',
    action: 'Open preferences',
  },
];

const containerVariants = {
  initial: { opacity: 0 },
  animate: {
    opacity: 1,
    transition: { staggerChildren: 0.1, delayChildren: 0.2 }
  }
};

const itemVariants = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.5, ease: [0.16, 1, 0.3, 1] } },
  exit: { opacity: 0, y: -20, transition: { duration: 0.3 } }
};

const tabVariants = {
  initial: { opacity: 0, y: 20, filter: 'blur(10px)' },
  animate: { opacity: 1, y: 0, filter: 'blur(0px)' },
  exit: { opacity: 0, y: -20, filter: 'blur(10px)' },
};

function SectionCard({ title, copy, action, onClick, loading }) {
  return (
    <motion.div 
      whileHover={{ y: -8, transition: { duration: 0.2 } }}
      variants={itemVariants}
      className="group rounded-3xl border border-white/10 bg-white/5 p-5 shadow-[0_24px_80px_rgba(15,23,42,0.25)] transition-all duration-300 hover:border-cyan-300/60 hover:bg-white/10 hover:shadow-cyan-500/10 hover:shadow-2xl"
    >
      <div className="flex items-start justify-between gap-4">
        <div>
          <h3 className="text-lg font-semibold text-white">{title}</h3>
          <p className="mt-2 text-sm leading-6 text-slate-300">{copy}</p>
        </div>
        <ChevronRight className="mt-0.5 h-5 w-5 text-slate-400 transition-transform group-hover:translate-x-1" />
      </div>
      <button
        type="button"
        onClick={onClick}
        disabled={loading}
        className="mt-5 inline-flex items-center gap-2 rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-2 text-sm font-semibold text-cyan-100 transition hover:border-cyan-300/40 hover:bg-cyan-400/10"
      >
        {loading ? <Spinner size="sm" /> : action}
        {!loading && <ArrowRight className="h-4 w-4" />}
      </button>
    </motion.div>
  );
}

function TabPanel({ activeTab, calendars = [], documents = [], events = [], loading = false, onAction, onDeleteEvent, onReorderDocs, isAnalyzing, selectedDocId, onSelectDoc, selectedDocIds, onToggleDoc, onSelectAll }) {
  if (loading) {
    return (
      <div className="space-y-4">
        <div className="grid gap-4 lg:grid-cols-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="rounded-3xl border border-white/10 bg-white/5 p-5 animate-pulse">
              <div className="h-4 bg-white/10 rounded w-24 mb-3"></div>
              <div className="h-3 bg-white/10 rounded w-full mb-2"></div>
              <div className="h-3 bg-white/10 rounded w-4/5"></div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  const selectedDocument = documents.find(d => d.id === selectedDocId) || documents[0];

  const parseKeyPoints = (kp) => {
    if (!kp) return [];
    try {
      return typeof kp === 'string' ? JSON.parse(kp) : kp;
    } catch (e) {
      // Fallback for newline separated or other formats
      return typeof kp === 'string' ? kp.split('\n').filter(Boolean) : [];
    }
  };

  const handleDragStart = (e, index) => {
    e.dataTransfer.setData('draggedIndex', index);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  const handleDrop = (e, targetIndex) => {
    const draggedIndex = e.dataTransfer.getData('draggedIndex');
    onReorderDocs(parseInt(draggedIndex), targetIndex);
  };

  if (activeTab === 'documents') {
    return (
      <motion.div 
        variants={tabVariants}
        initial="initial"
        animate="animate"
        exit="exit"
        className="space-y-6"
        variants={containerVariants}
      >
        <motion.div className="grid gap-4 lg:grid-cols-3" variants={containerVariants}>
          {documentCards.map((card) => (
            <SectionCard 
              key={card.title} 
              {...card} 
              onClick={() => onAction(card.action)} 
              loading={card.action === 'Analyze now' && isAnalyzing}
            />
          ))}
        </motion.div>
        <motion.div className="grid gap-6 md:grid-cols-[1.1fr_1.9fr]" variants={containerVariants}>
          <motion.div className="rounded-3xl border border-white/10 bg-white/5 p-6" variants={itemVariants}>
            <div className="flex items-center justify-between mb-4">
              <h4 className="text-lg font-semibold text-white">Recent uploads</h4>
              {documents.length > 0 && (
                <button 
                  onClick={onSelectAll}
                  className="text-[10px] font-bold uppercase tracking-wider text-cyan-400 hover:text-cyan-300"
                >
                  {selectedDocIds.size === documents.length ? 'Deselect All' : 'Select All'}
                </button>
              )}
            </div>
            
            {selectedDocIds.size > 0 && (
              <div className="mb-4 flex items-center justify-between rounded-xl bg-cyan-400/10 p-2 border border-cyan-400/20">
                <span className="text-xs font-bold text-cyan-200">{selectedDocIds.size} selected</span>
                <button onClick={() => onAction('Bulk Delete')} className="text-xs font-bold text-rose-400 hover:text-rose-300">Delete Selected</button>
              </div>
            )}

            {documents.length > 0 ? (
              <ul className="mt-4 space-y-3 text-sm text-slate-300">
                {documents.slice(0, 5).map((doc, index) => (
                  <li 
                    key={doc.id} 
                    draggable
                    onDragStart={(e) => handleDragStart(e, index)}
                    onDragOver={handleDragOver}
                    onDrop={(e) => handleDrop(e, index)}
                    onClick={() => onSelectDoc(doc.id)}
                    className={`flex cursor-move items-center justify-between gap-4 rounded-xl p-2 transition hover:bg-white/5 ${selectedDocId === doc.id ? 'bg-cyan-300/10 border border-cyan-300/20' : 'border border-transparent'}`}
                  >
                    <div className="flex items-center gap-3 flex-1 min-w-0">
                      <input 
                        type="checkbox"
                        checked={selectedDocIds.has(doc.id)}
                        onClick={(e) => e.stopPropagation()}
                        onChange={(e) => onToggleDoc(doc.id)}
                        className="h-4 w-4 rounded border-white/10 bg-slate-900 text-cyan-500 focus:ring-cyan-500/50"
                      />
                      <div className="flex flex-col min-w-0">
                      <span className="truncate font-medium">{doc.title || doc.file_name}</span>
                      {doc.status === 'processing' && (
                        <div className="mt-1.5 h-1 w-full overflow-hidden rounded-full bg-slate-800">
                          <div className="h-full w-2/3 animate-[shimmer_2s_infinite] bg-gradient-to-r from-cyan-500 to-blue-500" />
                        </div>
                      )}
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      {doc.status === 'processing' ? (
                        <span className="animate-pulse text-[10px] font-bold text-cyan-400">ANALYZING</span>
                      ) : (
                        <span className="text-cyan-200 text-xs">{doc.file_type}</span>
                      )}
                    </div>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="mt-4 text-sm text-slate-400">No documents yet. Upload one to get started!</p>
            )}
            <div className="mt-6 pt-6 border-t border-white/10">
              <p className="text-sm leading-6 text-slate-300">
                Total documents: <span className="text-cyan-200 font-semibold">{documents.length}</span>
              </p>
            </div>
          </motion.div>

          <motion.div className="rounded-3xl border border-white/10 bg-slate-950/40 p-6" variants={itemVariants}>
            {selectedDocument ? (
              <div className="space-y-6">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3 text-cyan-200">
                    <Sparkles className="h-5 w-5" />
                    <span className="text-sm font-semibold uppercase tracking-[0.2em]">AI Insights</span>
                  </div>
                  {selectedDocument.sentiment && (
                    <span className={`rounded-full px-3 py-1 text-[10px] font-bold uppercase tracking-wider ${
                      selectedDocument.sentiment === 'POSITIVE' ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30' :
                      selectedDocument.sentiment === 'NEGATIVE' ? 'bg-rose-500/20 text-rose-400 border border-rose-500/30' :
                      'bg-slate-500/20 text-slate-400 border border-slate-500/30'
                    }`}>
                      {selectedDocument.sentiment}
                    </span>
                  )}
                </div>
                
                <div>
                  <h3 className="text-xl font-semibold text-white truncate">{selectedDocument.title || selectedDocument.file_name}</h3>
                  <div className="mt-4">
                    <h4 className="text-xs font-bold uppercase tracking-widest text-slate-400">Summary</h4>
                    <p className="mt-2 text-sm leading-relaxed text-slate-300">
                      {selectedDocument.summary || "Analysis pending. Click 'Analyze now' to process this document."}
                    </p>
                  </div>

                  {selectedDocument.key_points && (
                    <div className="mt-6">
                      <h4 className="text-xs font-bold uppercase tracking-widest text-slate-400">Key Takeaways</h4>
                      <ul className="mt-3 space-y-2">
                        {parseKeyPoints(selectedDocument.key_points).map((point, idx) => (
                          <li key={idx} className="flex items-start gap-3 text-sm text-slate-300">
                            <div className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-cyan-400" />
                            {point}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>
            ) : (
              <div className="flex h-full flex-col items-center justify-center text-center">
                <FileText className="h-12 w-12 text-slate-600 mb-4" />
                <p className="text-slate-400">Select a document to view AI-generated insights</p>
              </div>
            )}
          </motion.div>
        </motion.div>
      </motion.div>
    );
  }

  if (activeTab === 'settings') {
    return (
      <motion.div 
        variants={tabVariants}
        initial="initial"
        animate="animate"
        exit="exit"
        className="space-y-6"
        variants={containerVariants}
      >
        <motion.div className="grid gap-4 lg:grid-cols-3" variants={containerVariants}>
          {settingCards.map((card) => (
            <SectionCard 
              key={card.title} 
              {...card} 
              onClick={() => onAction(card.action)} 
            />
          ))}
        </motion.div>
        <motion.div className="grid gap-6 lg:grid-cols-3" variants={containerVariants}>
          <motion.div className="rounded-3xl border border-white/10 bg-white/5 p-6" variants={itemVariants}>
            <h3 className="text-xl font-semibold text-white">Account status</h3>
            <div className="mt-4 space-y-3 text-sm text-slate-300">
              <div className="flex items-center justify-between"><span>Email verified</span><span className="text-emerald-300">Protected</span></div>
              <div className="flex items-center justify-between"><span>Token auth</span><span className="text-emerald-300">Active</span></div>
              <div className="flex items-center justify-between"><span>Local mode</span><span className="text-emerald-300">Enabled</span></div>
            </div>
          </motion.div>
          <motion.div className="rounded-3xl border border-white/10 bg-white/5 p-6" variants={itemVariants}>
            <h3 className="text-xl font-semibold text-white">Sentiment Overview</h3>
            <div className="mt-4 h-[250px] flex items-center justify-center">
              <SentimentChart 
                data={Object.entries(
                  documents.reduce((acc, doc) => {
                    if (doc.sentiment) acc[doc.sentiment] = (acc[doc.sentiment] || 0) + 1;
                    return acc;
                  }, {})
                ).map(([name, value]) => ({ name, value }))} 
              />
            </div>
          </motion.div>
          <motion.div className="rounded-3xl border border-white/10 bg-slate-950/40 p-6" variants={itemVariants}>
            <h3 className="text-xl font-semibold text-white">Security controls</h3>
            <p className="mt-3 text-sm leading-6 text-slate-300">
              Password hashing, JWT issuance, and encryption are fully operational in local development mode.
            </p>
          </motion.div>
        </motion.div>
      </motion.div>
    );
  }

  return (
    <motion.div 
      variants={tabVariants}
      initial="initial"
      animate="animate"
      exit="exit"
      className="space-y-6"
      variants={containerVariants}
    >
      <motion.div 
        className="grid gap-4 lg:grid-cols-3"
        variants={containerVariants}
      >
        {calendarCards.map((card) => (
          <SectionCard 
            key={card.title} 
            {...card} 
            onClick={() => onAction(card.action)} 
          />
        ))}
      </motion.div>
      <motion.div className="grid gap-6 md:grid-cols-[1.25fr_0.75fr]" variants={containerVariants}>
        <motion.div className="rounded-3xl border border-white/10 bg-slate-950/40 p-6" variants={itemVariants}>
          <div className="flex items-center gap-3 text-cyan-200">
            <Calendar className="h-5 w-5" />
            <span className="text-sm font-semibold uppercase tracking-[0.2em]">Calendar overview</span>
          </div>
          <h3 className="mt-4 text-2xl font-semibold text-white">A dashboard that scales from phone to desktop.</h3>
          <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-300">
            Total calendars: <span className="text-cyan-200 font-semibold">{calendars.length}</span>
          </p>
        </motion.div>
        <motion.div className="rounded-3xl border border-white/10 bg-white/5 p-6" variants={itemVariants}>
          <h4 className="text-lg font-semibold text-white">Upcoming agenda</h4>
          {events.length > 0 ? (
            <ul className="mt-4 space-y-3 text-sm text-slate-300">
              {events.slice(0, 5).map((event) => (
                <li key={event.id} className="flex items-center justify-between gap-4 rounded-xl p-1 transition hover:bg-white/5">
                  <div className="min-w-0">
                    <p className="truncate font-medium text-white">{event.title}</p>
                    <p className="text-[11px] text-slate-400">
                      {new Date(event.start_time).toLocaleDateString()} • {new Date(event.start_time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="shrink-0 rounded-full border border-cyan-300/20 bg-cyan-300/10 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-cyan-200">
                      {event.event_type}
                    </span>
                    <button 
                      onClick={() => onDeleteEvent(event.calendar_id, event.id)}
                      className="p-1.5 text-slate-400 hover:text-rose-400 transition-colors"
                      title="Delete event"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          ) : calendars.length > 0 ? (
            <p className="mt-4 text-sm text-slate-400 italic">No upcoming events found.</p>
          ) : (
            <p className="mt-4 text-sm text-slate-400">Create a calendar first to start scheduling.</p>
          )}
        </motion.div>
      </motion.div>
    </motion.div>
  );
}

export const DashboardPage = () => {
  const { user } = useAuthStore();
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState('calendar');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [calendars, setCalendars] = useState([]);
  const [events, setEvents] = useState([]);
  const [availableSlots, setAvailableSlots] = useState([]);
  const [suggestion, setSuggestion] = useState(null);
  const [notification, setNotification] = useState(null);
  const [formError, setFormError] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [selectedDocId, setSelectedDocId] = useState(null);
  const [selectedDocIds, setSelectedDocIds] = useState(new Set());
  const [activeModal, setActiveModal] = useState(null);

  const activeTabConfig = tabs.find((tab) => tab.id === activeTab) ?? tabs[0];

  const fetchEvents = async (cals) => {
    if (cals && cals.length > 0) {
      // Fetch events from the primary/first calendar for the agenda view
      const eventResponse = await calendarService.getEvents(cals[0].id);
      setEvents(eventResponse.data);
    }
  };

  // Fetch data when tab changes
  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        if (activeTab === 'calendar') {
          const response = await calendarService.getCalendars();
          setCalendars(response.data);
          await fetchEvents(response.data);
        } else if (activeTab === 'documents' || activeTab === 'settings') {
          const response = await documentService.getDocuments();
          setDocuments(response.data);
        }
      } catch (error) {
        console.error(`Failed to fetch ${activeTab} data:`, error);
      } finally {
        setLoading(false);
      }
    };

    if (user) {
      fetchData();
    }
  }, [activeTab, user]);

  // Setup Realtime Subscription
  useEffect(() => {
    if (!user) return;

    const channel = supabase
      .channel('document-updates')
      .on(
        'postgres_changes',
        {
          event: 'UPDATE',
          schema: 'public',
          table: 'documents',
          filter: `user_id=eq.${user.id}`,
        },
        (payload) => {
          setDocuments((currentDocs) =>
            currentDocs.map((doc) => (doc.id === payload.new.id ? payload.new : doc))
          );
        }
      )
      .subscribe();

    return () => {
      supabase.removeChannel(channel);
    };
  }, [user]);

  const handleLogout = () => {
    // Centralized logout logic via the store
    useAuthStore.setState({ user: null, accessToken: null });
    navigate('/login');
  };

  const toggleDocSelection = (id) => {
    const next = new Set(selectedDocIds);
    if (next.has(id)) next.delete(id);
    else next.add(id);
    setSelectedDocIds(next);
  };

  const selectAllDocs = () => {
    if (selectedDocIds.size === documents.length) {
      setSelectedDocIds(new Set());
    } else {
      setSelectedDocIds(new Set(documents.map(d => d.id)));
    }
  };

  const showToast = (message, type = 'info') => {
    setNotification({ message, type });
    setTimeout(() => setNotification(null), 5000);
  };

  const handleCreateEvent = async (eventData) => {
    setLoading(true);
    setFormError(null);
    try {
      const { calendar_id, ...data } = eventData;
      await calendarService.createEvent(calendar_id, data);
      await fetchEvents(calendars);
      setActiveModal(null);
      showToast('Event created successfully!', 'success');
    } catch (error) {
      const message = error.response?.data?.detail || 'Failed to create event';
      if (error.response?.status === 409) {
        setFormError('Conflict Warning: This time slot is already occupied.');
        showToast('Schedule Conflict Detected', 'error');
      } else {
        setFormError(message);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteEvent = async (calendarId, eventId) => {
    if (!window.confirm('Are you sure you want to delete this event?')) return;
    
    setLoading(true);
    try {
      await calendarService.deleteEvent(calendarId, eventId);
      // Refresh events list after deletion
      await fetchEvents(calendars);
    } catch (error) {
      console.error('Failed to delete event:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleViewSlots = async (params) => {
    setLoading(true);
    try {
      if (calendars.length > 0) {
        // We check availability for the first calendar by default
        const response = await calendarService.getAvailableSlots(calendars[0].id, params);
        setAvailableSlots(response.data);
      }
    } catch (error) {
      console.error('Failed to fetch available slots:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleBulkDelete = async () => {
    if (!window.confirm(`Are you sure you want to delete ${selectedDocIds.size} documents?`)) return;
    setLoading(true);
    try {
      // We use the new bulk endpoint
      await documentService.deleteBulk(Array.from(selectedDocIds));
      const response = await documentService.getDocuments();
      setDocuments(response.data);
      setSelectedDocIds(new Set());
      showToast(`${selectedDocIds.size} documents deleted`, 'success');
    } catch (error) {
      showToast('Bulk deletion failed', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleReorderDocs = (dragIndex, dropIndex) => {
    const newDocs = [...documents];
    const [draggedItem] = newDocs.splice(dragIndex, 1);
    newDocs.splice(dropIndex, 0, draggedItem);
    setDocuments(newDocs);
    showToast('Order updated', 'success');
  };

  const handleSmartSchedule = async (params) => {
    setLoading(true);
    try {
      // Assuming calendarService has this method or we use the available-slots logic
      const response = await calendarService.getMeetingSuggestion(params);
      setSuggestion(response.data);
    } catch (error) {
      showToast('Could not find a common free time', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleUploadDocument = async (file) => {
    setLoading(true);
    try {
      await documentService.uploadDocument(file);
      const response = await documentService.getDocuments();
      setDocuments(response.data);
      setActiveModal(null);
    } catch (error) {
      console.error('Failed to upload document:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAction = async (action) => {
    console.log(`Action triggered: ${action}`);
    
    switch (action) {
      case 'Create event':
        setActiveModal('CREATE_EVENT');
        break;
      case 'View slots':
        setActiveModal('VIEW_SLOTS');
        break;
      case 'Analyze now':
        const docToAnalyze = selectedDocId || (documents.length > 0 ? documents[0].id : null);
        if (docToAnalyze) {
          setIsAnalyzing(true);
          try {
            // The API now returns immediately once the background task is queued
            const response = await documentService.analyzeDocument(docToAnalyze);
            console.log(response.data.message || 'Analysis queued');
            
            // Refresh the documents list to reflect the 'processing' status
            const docResponse = await documentService.getDocuments();
            setDocuments(docResponse.data);
            if (!selectedDocId) setSelectedDocId(docToAnalyze);
          } catch (error) {
            console.error('Analysis failed:', error);
          } finally {
            // Short delay before resetting UI state to provide visual feedback
            setTimeout(() => setIsAnalyzing(false), 800);
          }
        }
        break;
      case 'Upload file':
        setActiveModal('UPLOAD_DOCUMENT');
        break;
      case 'Bulk Delete':
        handleBulkDelete();
        break;
      case 'Share document':
        if (selectedDocId) {
          setActiveModal('SHARE_DOCUMENT');
        } else {
          console.warn('No document selected to share');
        }
        break;
      case 'Review schedule':
        setActiveTab('calendar'); // Jump to calendar tab if not already there
        break;
      case 'Edit profile':
        setActiveModal('EDIT_PROFILE');
        break;
      case 'Review security':
      case 'Open preferences':
        setActiveTab('settings');
        break;
      default:
        console.warn('Action not yet implemented:', action);
        break;
    }
  };

  const selectTab = (tabId) => {
    setActiveTab(tabId);
    setMobileMenuOpen(false);
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <div className="pointer-events-none fixed inset-0 bg-[radial-gradient(circle_at_top_left,_rgba(34,211,238,0.18),_transparent_34%),radial-gradient(circle_at_top_right,_rgba(59,130,246,0.14),_transparent_30%),linear-gradient(180deg,_rgba(2,6,23,0.95)_0%,_rgba(15,23,42,0.98)_100%)]" />
      <div className="relative mx-auto flex min-h-screen w-full max-w-[1600px] flex-col gap-4 p-4 sm:p-6 md:flex-row md:gap-6 md:p-8">
        <motion.aside 
          initial={{ x: -20, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
          className="hidden w-full flex-col rounded-[2rem] border border-white/10 bg-white/5 p-6 shadow-[0_24px_120px_rgba(15,23,42,0.35)] backdrop-blur md:flex md:w-80 md:sticky md:top-8 md:h-[calc(100vh-4rem)]"
        >
          <div>
            <div className="inline-flex rounded-2xl border border-cyan-300/20 bg-cyan-300/10 px-3 py-1 text-xs font-semibold uppercase tracking-[0.24em] text-cyan-200">
              Calendar & Document AI Suite
            </div>
            <h1 className="mt-5 text-3xl font-semibold text-white">Welcome back, {user?.full_name || 'User'}</h1>
            <p className="mt-3 text-sm leading-6 text-slate-300">One workspace for schedules, document intelligence, and account control.</p>
          </div>

          <motion.div 
            className="mt-8 space-y-3"
            variants={containerVariants}
            initial="initial"
            animate="animate"
          >
            {tabs.map((tab) => {
              const Icon = tab.icon;
              const isActive = activeTab === tab.id;

              return (
                <motion.button
                  key={tab.id}
                  variants={itemVariants}
                    layout
                  type="button"
                    className={`relative flex w-full items-center gap-3 rounded-2xl border px-4 py-3 text-left transition-colors duration-200 ${
                    isActive
                        ? 'border-cyan-300/30 text-white'
                        : 'border-white/5 bg-slate-950/30 text-slate-300 hover:border-white/20 hover:bg-white/5'
                  }`}
                  onClick={() => setActiveTab(tab.id)}
                >
                    <Icon className={`relative z-10 h-5 w-5 ${isActive ? 'text-cyan-200' : 'text-slate-400'}`} />
                    <span className="relative z-10 font-medium">{tab.label}</span>
                    {isActive && (
                      <motion.div
                        layoutId="activeTabBackground"
                        className="absolute inset-0 z-0 rounded-2xl bg-cyan-300/10"
                        initial={false}
                        transition={{ type: "spring", bounce: 0.2, duration: 0.6 }}
                      />
                    )}
                </button>
              );
            })}
          </motion.div>

          <div className="mt-8 space-y-4 rounded-3xl border border-white/10 bg-slate-950/40 p-5">
            <div className="flex items-center gap-3">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-cyan-300/10 text-cyan-200">
                <LayoutDashboard className="h-5 w-5" />
              </div>
              <div>
                <p className="text-sm text-slate-400">Signed in as</p>
                <p className="font-semibold text-white">{user?.full_name || 'User'}</p>
              </div>
            </div>
            <button
              type="button"
              onClick={handleLogout}
              className="inline-flex w-full items-center justify-center gap-2 rounded-2xl bg-rose-500 px-4 py-3 font-semibold text-white transition hover:bg-rose-600"
            >
              <LogOut className="h-4 w-4" />
              Logout
            </button>
          </div>
        </motion.aside>

        <div className="flex min-w-0 flex-1 flex-col gap-4">
          <header className="sticky top-4 z-30 rounded-[1.75rem] border border-white/10 bg-slate-950/80 px-4 py-4 shadow-[0_20px_80px_rgba(15,23,42,0.35)] backdrop-blur sm:px-6 animate-in fade-in slide-in-from-top duration-700">
            <div className="flex items-center justify-between gap-4">
              <div className="flex min-w-0 items-center gap-3">
                <button
                  type="button"
                  className="inline-flex h-11 w-11 items-center justify-center rounded-2xl border border-white/10 bg-white/5 text-white transition hover:bg-white/10 md:hidden"
                  onClick={() => setMobileMenuOpen((value) => !value)}
                  aria-label="Toggle navigation"
                >
                  {mobileMenuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
                </button>
                <div className="min-w-0">
                  <div className="text-xs font-semibold uppercase tracking-[0.24em] text-cyan-200">{activeTabConfig.label}</div>
                  <h2 className="truncate text-xl font-semibold text-white sm:text-2xl">Calendar & AI Suite</h2>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <div className="hidden items-center gap-2 rounded-2xl border border-white/10 bg-white/5 px-3 py-2 text-sm text-slate-300 sm:flex">
                  <Sparkles className="h-4 w-4 text-cyan-200" />
                  Local workspace ready
                </div>
                <button
                  type="button"
                  onClick={handleLogout}
                  className="inline-flex items-center gap-2 rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm font-semibold text-white transition hover:border-rose-300/30 hover:bg-rose-500/15"
                >
                  <LogOut className="h-4 w-4" />
                  <span className="hidden sm:inline">Logout</span>
                </button>
              </div>
            </div>

            {mobileMenuOpen ? (
              <div className="mt-4 grid gap-3 md:hidden">
                {tabs.map((tab) => {
                  const Icon = tab.icon;
                  const isActive = activeTab === tab.id;

                  return (
                    <button
                      key={tab.id}
                      type="button"
                      className={`flex items-center gap-3 rounded-2xl border px-4 py-3 text-left transition ${
                        isActive
                          ? 'border-cyan-300/30 bg-cyan-300/10 text-white'
                          : 'border-white/10 bg-slate-950/30 text-slate-300'
                      }`}
                      onClick={() => selectTab(tab.id)}
                    >
                      <Icon className={`h-5 w-5 ${isActive ? 'text-cyan-200' : 'text-slate-400'}`} />
                      <div className="min-w-0">
                        <div className="font-medium">{tab.label}</div>
                        <div className="text-xs text-slate-400">{tab.subtitle}</div>
                      </div>
                    </button>
                  );
                })}
              </div>
            ) : null}
          </header>

          <motion.main 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.2 }}
            className="min-w-0 flex-1 space-y-4 rounded-[2rem] border border-white/10 bg-white/5 p-4 shadow-[0_24px_120px_rgba(15,23,42,0.28)] backdrop-blur sm:p-6 lg:p-8"
          >
            <motion.section className="grid gap-4 lg:grid-cols-[1.2fr_0.8fr_0.8fr]" variants={containerVariants}>
              <motion.div className="rounded-3xl border border-white/10 bg-slate-950/45 p-6 lg:p-8 lg:col-span-1" variants={itemVariants}>
                <div className="inline-flex rounded-2xl border border-cyan-300/20 bg-cyan-300/10 px-3 py-1 text-xs font-semibold uppercase tracking-[0.24em] text-cyan-200">
                  Ready for local use
                </div>
                <h3 className="mt-5 text-3xl font-semibold text-white">Proper mobile and desktop dashboard layout</h3>
                <p className="mt-3 text-sm leading-6 text-slate-300">
                  The dashboard now uses a responsive shell, compact mobile navigation, and larger-screen side navigation so the same features remain easy to reach on any device.
                </p>
              </motion.div>

              {dashboardHighlights.map((item) => {
                const Icon = item.icon;

                return (
                  <motion.div key={item.label} className="rounded-3xl border border-white/10 bg-white/5 p-6" variants={itemVariants}>
                    <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-cyan-300/10 text-cyan-200">
                      <Icon className="h-5 w-5" />
                    </div>
                    <p className="mt-5 text-sm text-slate-400">{item.label}</p>
                    <p className="mt-1 text-2xl font-semibold text-white">{item.value}</p>
                  </motion.div>
                );
              })}
            </motion.section>

            <section>
              <div className="mb-4 flex items-center justify-between gap-4">
                <div>
                  <p className="text-sm font-semibold uppercase tracking-[0.24em] text-cyan-200">Workspace</p>
                  <h3 className="mt-1 text-2xl font-semibold text-white">{activeTabConfig.title}</h3>
                  <p className="mt-2 text-sm text-slate-300">{activeTabConfig.subtitle}</p>
                </div>
              </div>
              <AnimatePresence mode="wait">
                <TabPanel 
                  key={activeTab}
                  activeTab={activeTab} 
                  calendars={calendars} 
                  documents={documents} 
                  events={events}
                  loading={loading} 
                  onAction={handleAction}
                  onReorderDocs={handleReorderDocs}
                  onDeleteEvent={handleDeleteEvent}
                  isAnalyzing={isAnalyzing}
                  selectedDocId={selectedDocId}
                  onSelectDoc={setSelectedDocId}
                  selectedDocIds={selectedDocIds}
                  onToggleDoc={toggleDocSelection}
                  onSelectAll={selectAllDocs}
                />
              </AnimatePresence>
            </section>
          </main>
        </div>

        <CreateEventModal 
          isOpen={activeModal === 'CREATE_EVENT'}
          onClose={() => setActiveModal(null)}
          calendars={calendars}
          onSubmit={handleCreateEvent}
          isLoading={loading}
          error={formError}
        />

        <SmartSchedulerModal 
          isOpen={activeModal === 'SMART_SCHEDULER'}
          onClose={() => { setActiveModal(null); setSuggestion(null); }}
          onSuggest={handleSmartSchedule}
          suggestion={suggestion}
          isLoading={loading}
        />

        <ViewSlotsModal 
          isOpen={activeModal === 'VIEW_SLOTS'}
          onClose={() => setActiveModal(null)}
          onFetchSlots={handleViewSlots}
          slots={availableSlots}
          isLoading={loading}
        />

        <UploadDocumentModal 
          isOpen={activeModal === 'UPLOAD_DOCUMENT'}
          onClose={() => setActiveModal(null)}
          onSubmit={handleUploadDocument}
          isLoading={loading}
        />

        <AnimatePresence>
          {notification && (
            <motion.div 
              initial={{ opacity: 0, x: 100, scale: 0.9 }}
              animate={{ opacity: 1, x: 0, scale: 1 }}
              exit={{ opacity: 0, x: 100, scale: 0.9 }}
              className={`fixed bottom-8 right-8 z-[100] flex items-center gap-3 rounded-2xl border px-6 py-4 shadow-2xl transition-all ${
                notification.type === 'error' ? 'border-rose-500/50 bg-rose-950/90 text-rose-200' :
                notification.type === 'success' ? 'border-emerald-500/50 bg-emerald-950/90 text-emerald-200' :
                'border-cyan-500/50 bg-slate-900/95 text-cyan-200'
              }`}
            >
              {notification.type === 'error' ? <AlertTriangle className="h-5 w-5" /> : <Sparkles className="h-5 w-5" />}
              <p className="font-semibold">{notification.message}</p>
              <button onClick={() => setNotification(null)} className="ml-4 opacity-50 hover:opacity-100">
                <X className="h-4 w-4" />
              </button>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
};
