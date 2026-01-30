# Quickstart Guide: Next.js Frontend for Task Management

## Prerequisites

- Node.js 18.x or higher
- npm or yarn package manager
- Access to the FastAPI backend service

## Setup Instructions

### 1. Clone and Initialize
```bash
# Create new Next.js project
npx create-next-app@latest frontend --typescript --tailwind --eslint
cd frontend

# Install additional dependencies
npm install axios
```

### 2. Environment Configuration
Create a `.env.local` file in the project root:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

### 3. Project Structure
Set up the following directory structure:
```
frontend/
├── app/
│   ├── globals.css
│   ├── layout.tsx
│   ├── page.tsx (landing page)
│   └── dashboard/
│       ├── page.tsx (task dashboard)
│       └── layout.tsx
├── components/
│   ├── ui/
│   │   ├── button.tsx
│   │   ├── card.tsx
│   │   ├── input.tsx
│   │   └── modal.tsx
│   ├── task/
│   │   ├── task-item.tsx
│   │   ├── task-list.tsx
│   │   └── task-actions.tsx
│   └── layout/
│       ├── header.tsx
│       └── navigation.tsx
├── services/
│   └── api/
│       ├── api-client.ts
│       └── task-api.ts
├── types/
│   └── task.ts
├── styles/
│   └── globals.css
└── .env.local
```

## Core Implementation

### 1. Type Definitions
Create `types/task.ts`:
```typescript
export interface Task {
  id: number;
  title: string;
  description?: string;
  completed: boolean;
  created_at: string;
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
```

### 2. API Service
Create `services/api/api-client.ts`:
```typescript
import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add request interceptor to include user_id in query params if needed
apiClient.interceptors.request.use((config) => {
  // Modify config as needed
  return config;
});

export default apiClient;
```

### 3. Task API Service
Create `services/api/task-api.ts`:
```typescript
import { Task, CreateTaskData, UpdateTaskData } from '@/types/task';
import { apiClient } from './api-client';

export const taskApi = {
  async getTasks(userId: string): Promise<Task[]> {
    const response = await apiClient.get(`/tasks?user_id=${userId}`);
    return response.data;
  },

  async createTask(taskData: CreateTaskData, userId: string): Promise<Task> {
    const response = await apiClient.post(`/tasks?user_id=${userId}`, taskData);
    return response.data;
  },

  async createBulkTasks(tasksData: CreateTaskData[], userId: string): Promise<Task[]> {
    const response = await apiClient.post(`/tasks/bulk?user_id=${userId}`, tasksData);
    return response.data;
  },

  async updateTask(taskId: number, taskData: UpdateTaskData, userId: string): Promise<Task> {
    const response = await apiClient.put(`/tasks/${taskId}?user_id=${userId}`, taskData);
    return response.data;
  },

  async toggleTaskCompletion(taskId: number, userId: string): Promise<Task> {
    const response = await apiClient.patch(`/tasks/${taskId}/complete?user_id=${userId}`);
    return response.data;
  },

  async deleteTask(taskId: number, userId: string): Promise<void> {
    await apiClient.delete(`/tasks/${taskId}?user_id=${userId}`);
  }
};
```

### 4. Dark Theme Configuration
Update `tailwind.config.ts`:
```typescript
import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        dark: {
          background: '#000000',
          surface: '#0f0f0f',
          primary: '#00ffff', // cyan
          accent: '#ff0000',  // red
          warning: '#ff7700'  // orange
        }
      },
    },
  },
  plugins: [],
}
export default config
```

## Running the Application

### Development
```bash
npm run dev
```

The application will be available at `http://localhost:3000`

### Production Build
```bash
npm run build
npm run start
```

## Key Components to Implement

### Task Item Component
A reusable component to display individual tasks with completion toggle and actions.

### Task List Component
A container component to display multiple tasks with filtering and sorting capabilities.

### Task Form Component
A form component for creating and editing tasks with validation.

### API Integration Layer
A service layer that handles all communication with the backend API with proper error handling.

## Next Steps

1. Implement the landing page with branding and navigation
2. Build the task dashboard with full CRUD functionality
3. Add responsive design and accessibility features
4. Implement loading states and error handling
5. Test API integration with the backend service