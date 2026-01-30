# Todo API with JWT Authentication

## Overview
This API provides task management functionality with JWT-based authentication. All endpoints require a valid JWT token in the Authorization header.

## Authentication
All API requests must include a valid JWT token in the Authorization header:
```
Authorization: Bearer <jwt_token_here>
```

The JWT token is issued by NextAuth via a backend-compatible endpoint and contains the user's identity. The user_id in the URL path is for API compatibility but the actual authorization is determined by the JWT token.

## Base URL
```
http://localhost:8000
```

## Endpoints

### Get all tasks
```
GET /api/{user_id}/tasks
```

**Headers:**
- `Authorization: Bearer <jwt_token>` (required)

**Path Parameters:**
- `user_id`: User ID (for API compatibility, JWT user_id used for authorization)

**Response:**
- `200`: Array of tasks belonging to authenticated user
- `401`: Unauthorized - Invalid or missing JWT

### Create a new task
```
POST /api/{user_id}/tasks
```

**Headers:**
- `Authorization: Bearer <jwt_token>` (required)

**Path Parameters:**
- `user_id`: User ID (for API compatibility, JWT user_id used for authorization)

**Request Body:**
```json
{
  "title": "string",
  "description": "string"
}
```

**Response:**
- `201`: Created task object
- `401`: Unauthorized - Invalid or missing JWT

### Get a specific task
```
GET /api/{user_id}/tasks/{id}
```

**Headers:**
- `Authorization: Bearer <jwt_token>` (required)

**Path Parameters:**
- `user_id`: User ID (for API compatibility, JWT user_id used for authorization)
- `id`: Task ID

**Response:**
- `200`: Task object if it belongs to authenticated user
- `401`: Unauthorized - Invalid or missing JWT
- `404`: Task not found or doesn't belong to user

### Update a task
```
PUT /api/{user_id}/tasks/{id}
```

**Headers:**
- `Authorization: Bearer <jwt_token>` (required)

**Path Parameters:**
- `user_id`: User ID (for API compatibility, JWT user_id used for authorization)
- `id`: Task ID

**Request Body:**
```json
{
  "title": "string",
  "description": "string",
  "completed": "boolean"
}
```

**Response:**
- `200`: Updated task object if it belongs to authenticated user
- `401`: Unauthorized - Invalid or missing JWT
- `404`: Task not found or doesn't belong to user

### Delete a task
```
DELETE /api/{user_id}/tasks/{id}
```

**Headers:**
- `Authorization: Bearer <jwt_token>` (required)

**Path Parameters:**
- `user_id`: User ID (for API compatibility, JWT user_id used for authorization)
- `id`: Task ID

**Response:**
- `204`: Success if task belonged to authenticated user
- `401`: Unauthorized - Invalid or missing JWT
- `404`: Task not found or doesn't belong to user

### Toggle task completion
```
PATCH /api/{user_id}/tasks/{id}/complete
```

**Headers:**
- `Authorization: Bearer <jwt_token>` (required)

**Path Parameters:**
- `user_id`: User ID (for API compatibility, JWT user_id used for authorization)
- `id`: Task ID

**Request Body:**
```json
{
  "completed": "boolean"
}
```

**Response:**
- `200`: Updated task object if it belongs to authenticated user
- `401`: Unauthorized - Invalid or missing JWT
- `404`: Task not found or doesn't belong to user

### Create multiple tasks (bulk)
```
POST /api/{user_id}/tasks/bulk
```

**Headers:**
- `Authorization: Bearer <jwt_token>` (required)

**Path Parameters:**
- `user_id`: User ID (for API compatibility, JWT user_id used for authorization)

**Request Body:**
```json
[
  {
    "title": "string",
    "description": "string"
  }
]
```

**Response:**
- `201`: Array of created task objects
- `401`: Unauthorized - Invalid or missing JWT

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 404 Not Found
```json
{
  "detail": "Task not found or does not belong to authenticated user"
}
```

## JWT Token Information
- Algorithm: HS256
- Expiration: 7 days
- Claims: user_id, email, exp, iat
- Secret: Stored in BETTER_AUTH_SECRET environment variable (shared with frontend NEXTAUTH_SECRET)