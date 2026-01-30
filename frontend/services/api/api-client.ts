import axios, { AxiosRequestConfig, AxiosResponse } from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8005';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Helper function to get backend-compatible JWT based on NextAuth session
export async function getBackendCompatibleJwt(): Promise<string | null> {
  // Get a backend-compatible JWT from our server-side API route
  try {
    const response = await fetch('/api/auth/get-backend-jwt');
    if (response.ok) {
      const data = await response.json();
      return data.token;
    }
    return null;
  } catch (error) {
    console.error('Error getting backend-compatible JWT:', error);
    return null;
  }
}

// Helper function to get current user ID from session
export async function getCurrentUserId(): Promise<string | null> {
  try {
    const response = await fetch('/api/auth/get-user-id');
    if (response.ok) {
      const data = await response.json();
      return data.user_id;
    }
    return null;
  } catch (error) {
    console.error('Error getting user ID:', error);
    return null;
  }
}

export default apiClient;