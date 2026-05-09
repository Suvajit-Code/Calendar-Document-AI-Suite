import React, { useState, useEffect } from 'react';
import { Clock, Users, AlertTriangle, CheckCircle } from 'lucide-react';
import { Modal, Input, Select, Button } from './Common';

export const CreateEventModal = ({ isOpen, onClose, calendars, onSubmit, isLoading, error }) => {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    start_time: '',
    end_time: '',
    calendar_id: '',
    event_type: 'meeting',
    recurrence: 'none'
  });

  useEffect(() => {
    if (isOpen && calendars.length > 0 && !formData.calendar_id) {
      setFormData(prev => ({ ...prev, calendar_id: calendars[0].id }));
    }
  }, [isOpen, calendars]);

  const eventTypes = [
    { label: 'Meeting', value: 'meeting' },
    { label: 'Task', value: 'task' },
    { label: 'Reminder', value: 'reminder' },
    { label: 'Deadline', value: 'deadline' },
    { label: 'Personal', value: 'personal' },
    { label: 'Work', value: 'work' },
  ];

  const recurrenceOptions = [
    { label: 'Does not repeat', value: 'none' },
    { label: 'Daily', value: 'FREQ=DAILY' },
    { label: 'Weekly', value: 'FREQ=WEEKLY' },
    { label: 'Monthly', value: 'FREQ=MONTHLY' },
    { label: 'Yearly', value: 'FREQ=YEARLY' },
  ];

  const handleSubmit = (e) => {
    e.preventDefault();
    const payload = {
      ...formData,
      recurrence_rule: formData.recurrence === 'none' ? null : formData.recurrence
    };
    const { recurrence, ...submitData } = payload;
    onSubmit(submitData);
  };

  return (
    <Modal 
      isOpen={isOpen} 
      onClose={onClose} 
      title="Create New Event"
      actions={
        <>
          <Button variant="secondary" onClick={onClose} disabled={isLoading}>Cancel</Button>
          <Button variant="primary" onClick={handleSubmit} disabled={isLoading}>
            {isLoading ? 'Creating...' : 'Create Event'}
          </Button>
        </>
      }
    >
      <div className="max-h-[70vh] overflow-y-auto px-1 text-slate-900">
        {error && (
          <div className="mb-4 flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-600">
            <AlertTriangle className="h-4 w-4 shrink-0" />
            <p>{error}</p>
          </div>
        )}
        <form onSubmit={handleSubmit} className="space-y-1">
          <Input 
            label="Title" 
            placeholder="Meeting with team"
            value={formData.title}
            onChange={(e) => setFormData({...formData, title: e.target.value})}
            required
          />
          <Select 
            label="Calendar"
            options={calendars.map(c => ({ label: c.name, value: c.id }))}
            value={formData.calendar_id}
            onChange={(e) => setFormData({...formData, calendar_id: e.target.value})}
            required
          />
          <div className="grid grid-cols-2 gap-4">
            <Input 
              label="Start Time" 
              type="datetime-local"
              value={formData.start_time}
              onChange={(e) => setFormData({...formData, start_time: e.target.value})}
              required
            />
            <Input 
              label="End Time" 
              type="datetime-local"
              value={formData.end_time}
              onChange={(e) => setFormData({...formData, end_time: e.target.value})}
              required
            />
          </div>
          <Select 
            label="Event Type"
            options={eventTypes}
            value={formData.event_type}
            onChange={(e) => setFormData({...formData, event_type: e.target.value})}
          />
          <Select 
            label="Recurrence"
            options={recurrenceOptions}
            value={formData.recurrence}
            onChange={(e) => setFormData({...formData, recurrence: e.target.value})}
          />
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">Description</label>
            <textarea 
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
              rows="3"
              value={formData.description}
              onChange={(e) => setFormData({...formData, description: e.target.value})}
            />
          </div>
        </form>
      </div>
    </Modal>
  );
};

export const SmartSchedulerModal = ({ isOpen, onClose, onSuggest, suggestion, isLoading }) => {
  const [emails, setEmails] = useState('');
  const [duration, setDuration] = useState(60);

  const handleSuggest = () => {
    const participantList = emails.split(',').map(e => e.trim()).filter(Boolean);
    onSuggest({ participants: participantList, duration });
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Smart Meeting Scheduler"
      actions={<Button variant="secondary" onClick={onClose}>Close</Button>}
    >
      <div className="space-y-6 text-slate-900">
        <p className="text-sm text-slate-500">
          Enter participant emails to find the best common available time based on everyone's calendar.
        </p>
        <div className="space-y-4">
          <Input 
            label="Participants (comma separated emails)" 
            placeholder="user1@example.com, user2@example.com"
            value={emails}
            onChange={(e) => setEmails(e.target.value)}
          />
          <Input 
            label="Meeting Duration (minutes)" 
            type="number"
            value={duration}
            onChange={(e) => setDuration(parseInt(e.target.value) || 60)}
          />
          <Button 
            className="w-full flex items-center justify-center gap-2" 
            onClick={handleSuggest} 
            disabled={isLoading || !emails}
          >
            <Users className="h-4 w-4" />
            {isLoading ? 'Analyzing Schedules...' : 'Suggest Best Time'}
          </Button>
        </div>

        {suggestion && (
          <div className="mt-6 rounded-2xl border border-emerald-200 bg-emerald-50 p-4">
            <div className="flex items-center gap-2 text-emerald-700 font-bold mb-2">
              <CheckCircle className="h-5 w-5" />
              <h4>Recommended Time Slot</h4>
            </div>
            <div className="space-y-1 text-emerald-900">
              <p className="text-lg font-semibold">
                {new Date(suggestion[0]).toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric' })}
              </p>
              <p className="text-emerald-700">
                {new Date(suggestion[0]).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })} 
                {' '}-{' '} 
                {new Date(suggestion[1]).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </p>
            </div>
            <Button 
              variant="success" 
              className="w-full mt-4 bg-emerald-600 hover:bg-emerald-700 text-white"
              onClick={() => {
                // Logic to transition to Create Event modal could go here
                onClose();
              }}
            >
              Use This Slot
            </Button>
          </div>
        )}

        {!suggestion && !isLoading && (
          <div className="text-center py-4 text-slate-400 text-sm italic">
            Click search to find potential times.
          </div>
        )}
      </div>
    </Modal>
  );
};

export const ViewSlotsModal = ({ isOpen, onClose, onFetchSlots, slots, isLoading }) => {
  const [params, setParams] = useState({
    start_date: new Date().toISOString().split('T')[0],
    end_date: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
    duration: 60,
  });

  const handleFetch = () => {
    onFetchSlots(params);
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Find Available Time"
      actions={
        <Button variant="secondary" onClick={onClose}>Close</Button>
      }
    >
      <div className="space-y-6 text-slate-900">
        <div className="grid grid-cols-2 gap-4">
          <Input 
            label="Start Date" 
            type="date"
            value={params.start_date}
            onChange={(e) => setParams({...params, start_date: e.target.value})}
          />
          <Input 
            label="End Date" 
            type="date"
            value={params.end_date}
            onChange={(e) => setParams({...params, end_date: e.target.value})}
          />
        </div>
        <Input 
          label="Duration (minutes)" 
          type="number"
          value={params.duration}
          onChange={(e) => setParams({...params, duration: parseInt(e.target.value) || 60})}
        />
        <Button 
          className="w-full" 
          onClick={handleFetch} 
          disabled={isLoading}
        >
          {isLoading ? 'Checking Availability...' : 'Search Availability'}
        </Button>

        <div className="mt-6 border-t border-slate-100 pt-4">
          <h4 className="text-xs font-bold uppercase tracking-widest text-slate-500 mb-3">Available Slots</h4>
          <div className="max-h-[300px] overflow-y-auto space-y-2 pr-2">
            {slots && slots.length > 0 ? (
              slots.map((slot, idx) => (
                <div 
                  key={idx} 
                  className="flex items-center justify-between p-3 rounded-xl border border-slate-200 bg-slate-50 hover:bg-white transition-colors"
                >
                  <div className="flex items-center gap-3">
                    <Clock className="h-4 w-4 text-cyan-600" />
                    <div className="text-sm">
                      <p className="font-semibold text-slate-800">
                        {new Date(slot[0]).toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' })}
                      </p>
                      <p className="text-slate-500">
                        {new Date(slot[0]).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })} - {new Date(slot[1]).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </p>
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-center py-8 text-sm text-slate-400 italic">
                {isLoading ? 'Searching...' : 'No available slots found for this range.'}
              </p>
            )}
          </div>
        </div>
      </div>
    </Modal>
  );
};