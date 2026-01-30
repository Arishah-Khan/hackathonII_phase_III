import { useState } from 'react';
import { Task } from '@/types/task';
import { taskApi } from '@/services/api/task-api';

interface UseTaskActionsReturn {
  loading: boolean;
  error: string | null;
  getTasks: () => Promise<Task[]>;
  createTask: (taskData: any) => Promise<Task>;
  createBulkTasks: (tasksData: any[]) => Promise<Task[]>;
  updateTask: (taskId: number, taskData: any) => Promise<Task>;
  toggleTaskCompletion: (taskId: number) => Promise<Task>;
  deleteTask: (taskId: number) => Promise<void>;
}

export const useTaskActions = (): UseTaskActionsReturn => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const executeApiCall = async <T,>(apiCall: () => Promise<T>): Promise<T> => {
    setLoading(true);
    setError(null);
    try {
      const result = await apiCall();
      return result;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'An unknown error occurred';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const getTasks = async (): Promise<Task[]> => {
    return executeApiCall(() => taskApi.getTasks());
  };

  const createTask = async (taskData: any): Promise<Task> => {
    return executeApiCall(() => taskApi.createTask(taskData));
  };

  const createBulkTasks = async (tasksData: any[]): Promise<Task[]> => {
    return executeApiCall(() => taskApi.createBulkTasks(tasksData));
  };

  const updateTask = async (taskId: number, taskData: any): Promise<Task> => {
    return executeApiCall(() => taskApi.updateTask(taskId, taskData));
  };

  const toggleTaskCompletion = async (taskId: number): Promise<Task> => {
    return executeApiCall(() => taskApi.toggleTaskCompletion(taskId));
  };

  const deleteTask = async (taskId: number): Promise<void> => {
    return executeApiCall(() => taskApi.deleteTask(taskId));
  };

  return {
    loading,
    error,
    getTasks,
    createTask,
    createBulkTasks,
    updateTask,
    toggleTaskCompletion,
    deleteTask
  };
};