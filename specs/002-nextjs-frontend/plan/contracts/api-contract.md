# API Contract: Task Management API Integration

## Base Configuration

### Environment Configuration
```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

### Default Values
- **Base URL**: `http://localhost:8000` (development)
- **Timeout**: 10 seconds for all requests
- **Retry Policy**: Up to 3 retries for network errors

## API Endpoints

### GET /tasks
**Purpose**: Fetch all tasks for a user

#### Request
- **Method**: GET
- **Path**: `/tasks`
- **Query Parameters**:
  - `user_id` (required): String identifier for the user
- **Headers**:
  - `Content-Type: application/json`

#### Response
- **Success (200)**:
  ```json
  [
    {
      "id": 1,
      "title": "Sample task",
      "description": "Task description",
      "completed": false,
      "created_at": "2026-01-06T10:00:00Z",
      "user_id": "user123"
    }
  ]
  ```
- **Error (401)**: Unauthorized
- **Error (500)**: Internal server error

#### Implementation
```typescript
async function getTasks(userId: string): Promise<Task[]> {
  const response = await fetch(`${API_BASE_URL}/tasks?user_id=${userId}`);
  if (!response.ok) {
    throw new Error(`Failed to fetch tasks: ${response.status}`);
  }
  return response.json();
}
```

### POST /tasks
**Purpose**: Create a single task

#### Request
- **Method**: POST
- **Path**: `/tasks`
- **Query Parameters**:
  - `user_id` (required): String identifier for the user
- **Headers**:
  - `Content-Type: application/json`
- **Body**:
  ```json
  {
    "title": "New task",
    "description": "Task description",
    "completed": false
  }
  ```

#### Response
- **Success (201)**:
  ```json
  {
    "id": 2,
    "title": "New task",
    "description": "Task description",
    "completed": false,
    "created_at": "2026-01-06T10:00:00Z",
    "user_id": "user123"
  }
  ```
- **Error (400)**: Validation error
- **Error (401)**: Unauthorized
- **Error (500)**: Internal server error

#### Implementation
```typescript
async function createTask(taskData: CreateTaskData, userId: string): Promise<Task> {
  const response = await fetch(`${API_BASE_URL}/tasks?user_id=${userId}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(taskData),
  });
  if (!response.ok) {
    throw new Error(`Failed to create task: ${response.status}`);
  }
  return response.json();
}
```

### POST /tasks/bulk
**Purpose**: Create multiple tasks at once

#### Request
- **Method**: POST
- **Path**: `/tasks/bulk`
- **Query Parameters**:
  - `user_id` (required): String identifier for the user
- **Headers**:
  - `Content-Type: application/json`
- **Body**:
  ```json
  [
    {
      "title": "Task 1",
      "description": "First task",
      "completed": false
    },
    {
      "title": "Task 2",
      "description": "Second task",
      "completed": true
    }
  ]
  ```

#### Response
- **Success (201)**:
  ```json
  [
    {
      "id": 3,
      "title": "Task 1",
      "description": "First task",
      "completed": false,
      "created_at": "2026-01-06T10:00:00Z",
      "user_id": "user123"
    },
    {
      "id": 4,
      "title": "Task 2",
      "description": "Second task",
      "completed": true,
      "created_at": "2026-01-06T10:00:00Z",
      "user_id": "user123"
    }
  ]
  ```
- **Error (400)**: Validation error
- **Error (401)**: Unauthorized
- **Error (500)**: Internal server error

#### Implementation
```typescript
async function createBulkTasks(tasksData: CreateTaskData[], userId: string): Promise<Task[]> {
  const response = await fetch(`${API_BASE_URL}/tasks/bulk?user_id=${userId}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(tasksData),
  });
  if (!response.ok) {
    throw new Error(`Failed to create bulk tasks: ${response.status}`);
  }
  return response.json();
}
```

### PUT /tasks/{taskId}
**Purpose**: Update task details

#### Request
- **Method**: PUT
- **Path**: `/tasks/{taskId}`
- **Path Parameters**:
  - `taskId` (required): Number identifier for the task
- **Query Parameters**:
  - `user_id` (required): String identifier for the user
- **Headers**:
  - `Content-Type: application/json`
- **Body**:
  ```json
  {
    "title": "Updated task",
    "description": "Updated description",
    "completed": true
  }
  ```

#### Response
- **Success (200)**:
  ```json
  {
    "id": 1,
    "title": "Updated task",
    "description": "Updated description",
    "completed": true,
    "created_at": "2026-01-06T10:00:00Z",
    "user_id": "user123"
  }
  ```
- **Error (400)**: Validation error
- **Error (401)**: Unauthorized
- **Error (404)**: Task not found
- **Error (500)**: Internal server error

#### Implementation
```typescript
async function updateTask(taskId: number, taskData: UpdateTaskData, userId: string): Promise<Task> {
  const response = await fetch(`${API_BASE_URL}/tasks/${taskId}?user_id=${userId}`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(taskData),
  });
  if (!response.ok) {
    throw new Error(`Failed to update task: ${response.status}`);
  }
  return response.json();
}
```

### PATCH /tasks/{taskId}/complete
**Purpose**: Toggle task completion status

#### Request
- **Method**: PATCH
- **Path**: `/tasks/{taskId}/complete`
- **Path Parameters**:
  - `taskId` (required): Number identifier for the task
- **Query Parameters**:
  - `user_id` (required): String identifier for the user
- **Headers**:
  - `Content-Type: application/json`
- **Body**: Empty

#### Response
- **Success (200)**:
  ```json
  {
    "id": 1,
    "title": "Sample task",
    "description": "Task description",
    "completed": true,
    "created_at": "2026-01-06T10:00:00Z",
    "user_id": "user123"
  }
  ```
- **Error (401)**: Unauthorized
- **Error (404)**: Task not found
- **Error (500)**: Internal server error

#### Implementation
```typescript
async function toggleTaskCompletion(taskId: number, userId: string): Promise<Task> {
  const response = await fetch(`${API_BASE_URL}/tasks/${taskId}/complete?user_id=${userId}`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
    },
  });
  if (!response.ok) {
    throw new Error(`Failed to toggle task completion: ${response.status}`);
  }
  return response.json();
}
```

### DELETE /tasks/{taskId}
**Purpose**: Delete a task

#### Request
- **Method**: DELETE
- **Path**: `/tasks/{taskId}`
- **Path Parameters**:
  - `taskId` (required): Number identifier for the task
- **Query Parameters**:
  - `user_id` (required): String identifier for the user
- **Headers**:
  - `Content-Type: application/json`

#### Response
- **Success (204)**: No content
- **Error (401)**: Unauthorized
- **Error (404)**: Task not found
- **Error (500)**: Internal server error

#### Implementation
```typescript
async function deleteTask(taskId: number, userId: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/tasks/${taskId}?user_id=${userId}`, {
    method: 'DELETE',
    headers: {
      'Content-Type': 'application/json',
    },
  });
  if (!response.ok) {
    throw new Error(`Failed to delete task: ${response.status}`);
  }
}
```

## Error Handling

### HTTP Status Code Mapping
- **400**: BadRequestError - Validation or client error
- **401**: UnauthorizedError - Authentication required
- **404**: NotFoundError - Resource not found
- **500**: InternalServerError - Server error
- **Network Error**: NetworkError - Connectivity issues

### Error Response Format
```typescript
interface ApiError {
  message: string;
  status: number;
  details?: any;
}
```