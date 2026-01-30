import { Task, CreateTaskData, UpdateTaskData } from './task';

export type LoadingState = 'idle' | 'loading' | 'succeeded' | 'failed';

export interface TaskListState {
  tasks: Task[];
  loadingState: LoadingState;
  error: string | null;
}

export interface FormState {
  data: CreateTaskData | UpdateTaskData;
  errors: Record<string, string>;
  submitting: boolean;
}

export interface TaskItemProps {
  task: Task;
  onToggle: (id: number) => void;
  onDelete: (id: number) => void;
  onEdit: (task: Task) => void;
}

export interface TaskListProps {
  tasks: Task[];
  onToggle: (id: number) => void;
  onDelete: (id: number) => void;
  onEdit: (task: Task) => void;
}

export interface TaskFormProps {
  onSubmit: (data: CreateTaskData) => void;
  onCancel: () => void;
  initialData?: Task;
}

export interface BulkTaskFormProps {
  onSubmit: (data: CreateTaskData[]) => void;
  onCancel: () => void;
}