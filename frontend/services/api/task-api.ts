import { Task, CreateTaskData, UpdateTaskData } from '@/types/task';
import { getBackendCompatibleJwt } from './api-client';
import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8005';

async function createAuthenticatedClient() {
  const token = await getBackendCompatibleJwt();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  };

  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  return axios.create({
    baseURL: API_BASE_URL,
    timeout: 10000,
    headers,
  });
}

export const taskApi = {
  async getTasks(): Promise<Task[]> {
    // Use a placeholder userId since backend will extract from JWT; the actual user is determined from the token
    const client = await createAuthenticatedClient();
    const response = await client.get(`/api/my/tasks`);
    return response.data;
  },

  async createTask(taskData: CreateTaskData): Promise<Task> {
    // Use a placeholder userId since backend will extract from JWT; the actual user is determined from the token
    const client = await createAuthenticatedClient();
    const response = await client.post(`/api/my/tasks`, taskData);
    return response.data;
  },

  async createBulkTasks(tasksData: CreateTaskData[]): Promise<Task[]> {
    // Use a placeholder userId since backend will extract from JWT; the actual user is determined from the token
    const client = await createAuthenticatedClient();
    const response = await client.post(`/api/my/tasks/bulk`, tasksData);
    return response.data;
  },

  async updateTask(taskId: number, taskData: UpdateTaskData): Promise<Task> {
    // Use a placeholder userId since backend will extract from JWT; the actual user is determined from the token
    const client = await createAuthenticatedClient();
    const response = await client.put(`/api/my/tasks/${taskId}`, taskData);
    return response.data;
  },

  async toggleTaskCompletion(taskId: number): Promise<Task> {
    // Use a placeholder userId since backend will extract from JWT; the actual user is determined from the token
    const client = await createAuthenticatedClient();
    const response = await client.patch(`/api/my/tasks/${taskId}/complete`);
    return response.data;
  },

  async deleteTask(taskId: number): Promise<void> {
    // Use a placeholder userId since backend will extract from JWT; the actual user is determined from the token
    const client = await createAuthenticatedClient();
    await client.delete(`/api/my/tasks/${taskId}`);
  }
};