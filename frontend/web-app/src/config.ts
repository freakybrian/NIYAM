// Single source of truth for the backend URL.
export const API_URL: string = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '');
export const APP_VERSION = '0.1.0 (prototype)';
