import { ApiError } from '@/types/api';

export class ApiErrorHandler {
  static handle(error: any): ApiError {
    if (error.response) {
      // Server responded with error status
      return {
        message: error.response.data?.error || `Server error: ${error.response.status}`,
        status: error.response.status,
        details: error.response.data?.details || error.response.data
      };
    } else if (error.request) {
      // Request was made but no response received
      return {
        message: 'Network error: Unable to reach server',
        status: 0,
        details: error.request
      };
    } else {
      // Something else happened
      return {
        message: error.message || 'Unknown error occurred',
        status: 0,
        details: error
      };
    }
  }
}

export const isApiError = (error: any): error is ApiError => {
  return error && typeof error.message === 'string' && typeof error.status === 'number';
};