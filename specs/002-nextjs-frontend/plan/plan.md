# Implementation Plan: Next.js Frontend for Task Management API

## Technical Context

**Feature**: Next.js Frontend for Task Management API
**Branch**: 002-nextjs-frontend
**Spec**: specs/002-nextjs-frontend/spec.md
**Constitution**: .specify/memory/constitution.md

### Architecture Overview
- **Frontend**: Next.js 15 with App Router
- **Styling**: Tailwind CSS with dark theme
- **Type Safety**: TypeScript throughout
- **API Integration**: Direct integration with existing FastAPI backend
- **State Management**: Client-side state management with React hooks

### Dependencies and Constraints
- **Backend API**: FastAPI endpoints with user_id query parameter (authentication not yet implemented)
- **Environment**: NEXT_PUBLIC_API_BASE_URL for API configuration
- **Design System**: Custom dark theme with specific color palette (black/near-black, cyan, red, orange)

### Technology Stack
- Next.js 15 (App Router)
- TypeScript
- Tailwind CSS
- Axios for API calls
- React Hooks for state management

### Key Unknowns
- API base URL for integration - RESOLVED in research.md
- User ID management strategy - RESOLVED in research.md
- Specific error handling patterns for API failures - RESOLVED in research.md

## Constitution Check

### Compliance Verification
- [x] Frontend uses Next.js (specifies Next.js 15 with App Router) - Compliant
- [x] UI components are responsive and user-friendly - Compliant
- [x] Follows Next.js best practices for routing and data fetching - Compliant
- [ ] Authentication integration (constitution requires JWT, but spec indicates not implemented yet) - **PARTIALLY COMPLIANT**
- [x] API Contract compliance - Compliant (will consume existing endpoints)
- [x] Multi-User Isolation (handled by backend, frontend passes user_id) - Compliant

### Compliance Gaps and Mitigation
- **Authentication**: The specification indicates authentication is not yet implemented. This will be addressed in a future phase when backend authentication is ready. The frontend is designed to accommodate authentication when it becomes available.
- **API Contract**: The frontend will consume the existing backend API which may not fully match the constitution's defined endpoints. The current backend uses endpoints like `/tasks?user_id=...` while the constitution specifies `/api/{user_id}/tasks`. This will require either backend updates or frontend adapter layer to ensure compatibility.

## Phase 0: Research & Resolution

### Research Tasks

#### 1. API Base URL Configuration
**Task**: Determine appropriate API base URL for integration
**Rationale**: The frontend needs to know where the FastAPI backend is hosted
**Resolution**: Will use environment variable NEXT_PUBLIC_API_BASE_URL with default fallback for development

#### 2. User ID Management Strategy
**Task**: Determine how user ID will be managed in the frontend
**Rationale**: The backend API requires user_id parameter for all operations
**Resolution**: Will implement user ID management via URL parameters or context, with future integration for authentication system

#### 3. Error Handling Patterns
**Task**: Research best practices for handling API errors in Next.js applications
**Rationale**: Need to provide good user experience when API calls fail
**Resolution**: Implement centralized error handling with user-friendly messages and retry mechanisms

#### 4. Dark Theme Implementation
**Task**: Research best practices for implementing consistent dark themes with Tailwind CSS
**Rationale**: The specification requires a specific dark theme with cyan, red, and orange accents
**Resolution**: Configure Tailwind with custom color palette and implement consistent styling patterns

## Phase 1: Design & Contracts

### Data Model

#### Task Entity
```typescript
interface Task {
  id: number;
  title: string;
  description?: string;
  completed: boolean;
  created_at: string; // ISO date string
  user_id: string;
}
```

#### Task Creation Data
```typescript
interface CreateTaskData {
  title: string;
  description?: string;
  completed?: boolean;
}
```

#### Task Update Data
```typescript
interface UpdateTaskData {
  title?: string;
  description?: string;
  completed?: boolean;
}
```

### API Contracts

#### GET /tasks?user_id={userId}
- **Purpose**: Fetch all tasks for a user
- **Request**: GET with user_id query parameter
- **Response**: Array of Task objects
- **Error Codes**: 401 (unauthorized), 500 (server error)

#### POST /tasks?user_id={userId}
- **Purpose**: Create a single task
- **Request**: POST with user_id query parameter and task data in body
- **Response**: Created Task object
- **Error Codes**: 400 (validation error), 401 (unauthorized), 500 (server error)

#### POST /tasks/bulk?user_id={userId}
- **Purpose**: Create multiple tasks at once
- **Request**: POST with user_id query parameter and array of task data in body
- **Response**: Array of created Task objects
- **Error Codes**: 400 (validation error), 401 (unauthorized), 500 (server error)

#### PUT /tasks/{taskId}?user_id={userId}
- **Purpose**: Update task details
- **Request**: PUT with taskId in path, user_id query parameter, and update data in body
- **Response**: Updated Task object
- **Error Codes**: 400 (validation error), 401 (unauthorized), 404 (not found), 500 (server error)

#### PATCH /tasks/{taskId}/complete?user_id={userId}
- **Purpose**: Toggle task completion status
- **Request**: PATCH with taskId in path, user_id query parameter
- **Response**: Updated Task object
- **Error Codes**: 401 (unauthorized), 404 (not found), 500 (server error)

#### DELETE /tasks/{taskId}?user_id={userId}
- **Purpose**: Delete a task
- **Request**: DELETE with taskId in path, user_id query parameter
- **Response**: No content
- **Error Codes**: 401 (unauthorized), 404 (not found), 500 (server error)

### Component Contracts

#### TaskItem Component
- **Props**: task (Task), onToggle (function), onDelete (function), onEdit (function)
- **Purpose**: Display individual task with action controls
- **Events**: Completion toggle, delete, edit

#### TaskList Component
- **Props**: tasks (Task[]), onToggle (function), onDelete (function), onEdit (function)
- **Purpose**: Display list of tasks with filtering capabilities
- **Events**: Task actions propagated to individual items

#### TaskForm Component
- **Props**: onSubmit (function), onCancel (function), initialData (optional Task)
- **Purpose**: Form for creating or editing a single task
- **Events**: Submit with task data, cancel

#### BulkTaskForm Component
- **Props**: onSubmit (function), onCancel (function)
- **Purpose**: Form for creating multiple tasks at once
- **Events**: Submit with array of task data, cancel

## Phase 2: Implementation Approach

### Development Strategy
1. Set up Next.js project with TypeScript and Tailwind CSS
2. Implement API service layer to interact with FastAPI backend
3. Create shared UI components with dark theme styling
4. Build landing page with branding and navigation
5. Implement task dashboard with full CRUD functionality
6. Add task creation forms (single and bulk)
7. Implement loading states and error handling
8. Add responsive design and accessibility features

### Implementation Order
1. **Project setup** - Next.js app structure and configuration
2. **API services** - API client and task API service
3. **Shared components** - Button, Card, Input, Modal components
4. **Task components** - TaskItem, TaskList, TaskActions
5. **Form components** - TaskForm, BulkTaskForm
6. **Layout components** - Header, Navigation, Footer
7. **Pages** - Landing page and dashboard page
8. **Styling** - Dark theme implementation and responsive design
9. **Testing** - Unit tests and integration tests

### Risk Mitigation
- **API dependency**: Implement API service layer early to validate backend integration
- **Design consistency**: Create design system components first
- **Performance**: Implement proper loading states and error boundaries
- **Accessibility**: Follow WCAG guidelines throughout development

## Phase 3: Quality Assurance

### Testing Strategy
- Unit tests for individual components
- Integration tests for API service layer
- End-to-end tests for critical user flows
- Accessibility testing with automated tools

### Code Quality
- TypeScript type checking
- ESLint and Prettier for code formatting
- Component documentation
- Performance monitoring

### Deployment Considerations
- Static asset optimization
- API URL configuration
- Environment-specific settings
- Error logging and monitoring

## Next Steps

1. Begin project setup with Next.js, TypeScript, and Tailwind CSS
2. Create API service layer to connect with FastAPI backend
3. Implement shared UI components with dark theme styling
4. Build landing page and task dashboard
5. Add task management functionality
6. Test and validate API integration
7. Implement error handling and loading states
8. Finalize responsive design and accessibility features