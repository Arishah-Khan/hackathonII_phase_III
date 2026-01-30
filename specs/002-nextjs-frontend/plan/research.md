# Research Findings: Next.js Frontend Implementation

## API Base URL Configuration

### Decision: Use Environment Variables with Fallback
Use NEXT_PUBLIC_API_BASE_URL environment variable with a default development value.

### Rationale
- Follows Next.js best practices for environment configuration
- Allows different URLs for development, staging, and production
- NEXT_PUBLIC_ prefix ensures variable is available in browser code
- Default fallback enables immediate development without configuration

### Implementation
```typescript
const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';
```

### Alternatives Considered
- Hardcoding API URL: Not flexible for different environments
- Runtime configuration: More complex without significant benefits

## User ID Management Strategy

### Decision: URL Parameter with Context Store
Use URL parameters initially, with a context store for user state management that can be easily upgraded when authentication is implemented.

### Rationale
- Matches current backend API design (user_id as query parameter)
- Context store provides centralized state management
- Easy to upgrade to authentication-based user ID when backend is ready
- Maintains consistency across the application

### Implementation
```typescript
// For initial implementation
const userId = new URLSearchParams(window.location.search).get('user_id') || 'default_user';

// With context store for state management
const UserContext = createContext<UserState>({
  userId: null,
  setUserId: () => {}
});
```

### Alternatives Considered
- Session storage: Less secure, harder to share state across components
- URL-only approach: Limited flexibility for future authentication

## Error Handling Patterns

### Decision: Centralized Error Handling with Toast Notifications
Implement a centralized error handling system with user-friendly toast notifications and optional retry mechanisms.

### Rationale
- Provides consistent error experience across the application
- Toast notifications are non-intrusive but visible
- Retry mechanisms improve user experience with intermittent failures
- Centralized handling reduces code duplication

### Implementation
```typescript
// Error boundary component
// Toast notification system
// API service error handling
```

### Alternatives Considered
- Inline error messages: Inconsistent user experience
- Modal error dialogs: More intrusive than necessary

## Dark Theme Implementation

### Decision: Tailwind CSS with Custom Configuration
Configure Tailwind CSS with custom dark theme colors and implement consistent styling patterns.

### Rationale
- Tailwind CSS provides utility-first approach for consistent styling
- Custom configuration allows precise color matching to specification
- Dark theme can be implemented with CSS variables for flexibility
- Supports both automatic and user-controlled dark mode

### Implementation
```javascript
// tailwind.config.js
module.exports = {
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
      }
    }
  }
}
```

### Alternatives Considered
- CSS modules: More verbose than Tailwind utilities
- Styled components: Additional complexity for this project size