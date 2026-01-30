# Todo Application Frontend with NextAuth

A Next.js-based frontend application for managing tasks with integrated NextAuth authentication.

## Features

- User authentication with NextAuth (signup, login, logout)
- JWT-based authentication for API calls
- Task management interface
- Responsive design with dark theme
- Automatic JWT token attachment to API requests
- User isolation - users can only see and modify their own tasks

## Tech Stack

- **Framework**: Next.js 14 with App Router
- **Styling**: Tailwind CSS
- **Authentication**: NextAuth with JWT tokens
- **API Client**: Axios with automatic JWT handling
- **UI Components**: React components

## Prerequisites

- Node.js 18 or higher
- NextAuth secret key for JWT signing
- Backend API running (typically on http://localhost:8000)

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd todo-frontend
   ```

2. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

3. Install dependencies:
   ```bash
   npm install
   ```

## Configuration

Create a `.env.local` file in the frontend root directory with the following variables:

```env
NEXT_PUBLIC_NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=your-super-secret-key-here-that-is-at-least-32-characters-long
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

The `NEXTAUTH_SECRET` must match the one used in the backend for proper JWT verification.

## Running the Application

1. Start the development server:
   ```bash
   npm run dev
   ```

2. Access the application at `http://localhost:3000`

## Authentication Flow

1. Users can sign up at `/signup` or log in at `/login`
2. Better Auth manages the user session and JWT token
3. Axios interceptors automatically attach the JWT token to all API requests
4. Users are redirected to login when JWT tokens expire or are invalid

## Project Structure

```
frontend/
├── app/
│   ├── login/page.tsx      # Login page with Better Auth integration
│   ├── signup/page.tsx     # Signup page with Better Auth integration
│   └── layout.tsx          # Root layout with AuthProvider
├── services/
│   └── api/
│       ├── api-client.ts   # Axios client with JWT interceptors
│       ├── task-api.ts     # Task API methods with JWT auth
│       └── types.ts        # API error handling utilities
├── src/
│   └── lib/
│       └── auth.ts         # NextAuth utilities and hooks
├── src/
│   └── context/
│       └── AuthContext.tsx # Custom auth context provider
├── app/
│   └── api/
│       └── auth/
│           └── [...nextauth]/
│               └── route.ts # NextAuth configuration
├── components/             # Reusable UI components
├── hooks/                  # Custom React hooks
├── types/                  # TypeScript type definitions
└── package.json            # Dependencies and scripts
```

## Development

- **Run development server**: `npm run dev`
- **Build for production**: `npm run build`
- **Start production server**: `npm start`
- **Lint code**: `npm run lint`