export interface ApiResponse<T = any> {
  data?: T;
  message?: string;
  error?: string;
  details?: any;
}

export interface ApiError {
  message: string;
  status: number;
  details?: any;
}

export type LoadingState = 'idle' | 'loading' | 'success' | 'error';