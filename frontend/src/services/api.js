import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Trip API
export const tripAPI = {
  planTrip: async (tripData) => {
    const response = await api.post('/trip/plan/', tripData);
    return response.data;
  },

  getTrip: async (tripId) => {
    const response = await api.get(`/trip/${tripId}/`);
    return response.data;
  },

  getTripSummary: async (tripId) => {
    const response = await api.get(`/trip/${tripId}/summary/`);
    return response.data;
  },
};

// Logs API
export const logsAPI = {
  getTripLogs: async (tripId) => {
    const response = await api.get(`/logs/trip/${tripId}/`);
    return response.data;
  },

  exportTripLogs: async (tripId) => {
    const response = await api.get(`/logs/trip/${tripId}/export/`, {
      responseType: 'blob',
    });
    return response.data;
  },
};

export default api;

