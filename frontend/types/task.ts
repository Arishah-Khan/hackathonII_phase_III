export interface Task {
  id: number;
  title: string;
  description?: string;
  completed: boolean;
  created_at: string; // ISO date string
  user_id: string;
}

export interface CreateTaskData {
  title: string;
  description?: string;
  completed?: boolean;
}

export interface UpdateTaskData {
  title?: string;
  description?: string;
  completed?: boolean;
}