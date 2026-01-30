---
title: Complete Skills Guide
description: Comprehensive guide to all available skills across all agents
---

# Skills Guide

This directory contains **skills** for specialized agents. Skills are invokable commands that help you build production-grade features faster by leveraging expert agents.

## Quick Start

```bash
# Scaffold a new API client
/api-client.scaffold Stripe payment API with OAuth2

# Design database schema
/db.design e-commerce system

# Create FastAPI endpoint
/fastapi.create-endpoint POST /api/users for user registration

# Build Next.js component
/nextjs.create-component SearchBar with autocomplete

# Setup authentication
/auth.setup-oauth Google OAuth2 for Next.js app
```

---

## Skills by Agent

### 🔐 Authentication & Authorization (auth-integration-agent)

| Skill | Description | Use When |
|-------|-------------|----------|
| `/auth.setup-oauth` | Setup OAuth2 integration (Google, GitHub, Microsoft) | Integrating social login |
| `/auth.setup-jwt` | Implement JWT authentication with refresh tokens | Building token-based auth |
| `/auth.setup-rbac` | Design role-based access control system | Need permission management |
| `/auth.review` | Security review of auth implementation | Before production deployment |
| `/auth.add-mfa` | Add multi-factor authentication | Enhanced security required |

**Example**:
```bash
/auth.setup-oauth GitHub OAuth for Next.js app
/auth.review app/api/auth/*
```

**Key Features**:
- OAuth 2.0 flows (Authorization Code, PKCE)
- JWT with access/refresh token rotation
- RBAC with role and permission management
- Security audits against OWASP standards
- MFA support (TOTP, SMS, email)

---

### 🗄️ Database Design (database-schema-agent)

| Skill | Description | Use When |
|-------|-------------|----------|
| `/db.design` | Design new database schema from requirements | Starting new project/feature |
| `/db.review` | Review schema for normalization and performance | Auditing existing schema |
| `/db.migrate` | Create safe migration strategy | Changing schema |
| `/db.optimize` | Optimize schema for query performance | Performance issues |
| `/db.add-indexes` | Add optimal indexes for query patterns | Slow queries |

**Example**:
```bash
/db.design e-commerce order management system
/db.review prisma/schema.prisma
```

**Key Features**:
- Normalization (up to BCNF)
- Index strategy for performance
- Constraints and data integrity
- Migration planning with zero-downtime
- PostgreSQL/MySQL/SQLite support

---

### ⚡ FastAPI Backend (fastapi-task-agent)

| Skill | Description | Use When |
|-------|-------------|----------|
| `/fastapi.create-endpoint` | Create new API endpoint with validation | Building REST API |
| `/fastapi.create-crud` | Generate full CRUD endpoints | Need complete resource API |
| `/fastapi.add-auth` | Add authentication to endpoints | Securing API |
| `/fastapi.add-validation` | Add comprehensive input validation | Data validation needed |
| `/fastapi.review` | Review FastAPI code for best practices | Code quality check |

**Example**:
```bash
/fastapi.create-endpoint POST /api/users for user registration
/fastapi.create-crud Product resource
```

**Key Features**:
- Pydantic models with validation
- Dependency injection patterns
- Async/await optimization
- Error handling with proper HTTP codes
- OpenAPI documentation

---

### ⚛️ Next.js Frontend (nextjs-ui-agent)

| Skill | Description | Use When |
|-------|-------------|----------|
| `/nextjs.create-component` | Create React component (Server or Client) | Building UI components |
| `/nextjs.create-page` | Create new Next.js page with routing | Adding new pages |
| `/nextjs.review` | Review components for performance/a11y | Quality assurance |
| `/nextjs.optimize` | Optimize component performance | Performance issues |
| `/nextjs.add-responsive` | Make components responsive | Mobile support needed |

**Example**:
```bash
/nextjs.create-component UserProfile card with avatar
/nextjs.create-page /dashboard with server-side data
```

**Key Features**:
- Server Components (default) vs Client Components
- Next.js 14+ App Router patterns
- Accessibility (WCAG AA compliance)
- Performance optimization (images, code splitting)
- Tailwind CSS / CSS Modules support

---

### 🌐 API Client Integration (api-client-agent)

| Skill | Description | Use When |
|-------|-------------|----------|
| `/api-client.scaffold` | Create production-ready API client | Integrating external API |
| `/api-client.review` | Review API client for best practices | Code quality check |
| `/api-client.add-auth` | Add authentication to client | API requires auth |
| `/api-client.add-retry` | Add retry logic and circuit breaker | Reliability required |
| `/api-client.from-openapi` | Generate client from OpenAPI spec | API has OpenAPI schema |
| `/api-client.test` | Generate comprehensive test suite | Need test coverage |

**Example**:
```bash
/api-client.scaffold Stripe payment API
/api-client.from-openapi https://api.example.com/openapi.json
```

**Key Features**:
- Type-safe TypeScript clients
- Retry logic with exponential backoff
- Circuit breaker pattern
- OAuth2/JWT/API Key auth support
- Error handling taxonomy
- 90%+ test coverage

---

## Common Workflows

### 🚀 Full-Stack Feature Development

```bash
# 1. Design database schema
/db.design user authentication system

# 2. Create FastAPI endpoints
/fastapi.create-crud User resource

# 3. Add authentication
/auth.setup-jwt access and refresh tokens

# 4. Build Next.js UI
/nextjs.create-page /login with email/password

# 5. Review everything
/db.review prisma/schema.prisma
/fastapi.review app/routers/users.py
/nextjs.review app/components/LoginForm.tsx
/auth.review app/api/auth/*
```

### 🔧 API Integration Project

```bash
# 1. Scaffold API client
/api-client.scaffold SendGrid email API

# 2. Add authentication
/api-client.add-auth API key authentication

# 3. Add resilience
/api-client.add-retry with circuit breaker

# 4. Generate tests
/api-client.test src/clients/sendgrid/client.ts

# 5. Review implementation
/api-client.review src/clients/sendgrid/
```

### 🛡️ Security Hardening

```bash
# 1. Review authentication
/auth.review app/api/auth/*

# 2. Add MFA
/auth.add-mfa TOTP-based authentication

# 3. Review database schema security
/db.review --focus security

# 4. Review API endpoints
/fastapi.review --focus security
```

### 📈 Performance Optimization

```bash
# 1. Optimize database
/db.optimize for read-heavy workload
/db.add-indexes for common queries

# 2. Optimize API
/fastapi.review --focus performance

# 3. Optimize frontend
/nextjs.optimize dashboard components
```

---

## Skill Composition (Handoffs)

Skills can chain together via **handoffs** for complete workflows:

### Example: Auth Setup Flow

```
/auth.setup-oauth → /auth.review → /auth.add-mfa
       ↓                 ↓              ↓
   OAuth setup     Security audit    Enhanced security
```

### Example: Database Flow

```
/db.design → /db.review → /db.migrate → /db.add-indexes
     ↓            ↓           ↓              ↓
  Design      Quality     Deploy          Optimize
  schema       check      changes         performance
```

Skills automatically suggest relevant handoffs:

```bash
$ /api-client.scaffold Stripe API
✅ Client created successfully

Suggested next steps:
  • /api-client.review - Review for best practices
  • /api-client.add-auth - Add OAuth2 authentication
  • /api-client.test - Generate test suite
```

---

## Best Practices

### 1. Always Review After Creation

```bash
# Create → Review → Fix → Deploy
/fastapi.create-endpoint POST /api/users
/fastapi.review app/routers/users.py  # Catch issues early
```

### 2. Design Before Implementing

```bash
# Design → Review → Implement
/db.design order management
/db.review design/schema.sql
# Then implement the schema
```

### 3. Test Everything

```bash
/api-client.scaffold MyAPI
/api-client.test src/clients/myapi/  # Generate tests
# Run: npm test
```

### 4. Security First

```bash
# For any auth work:
/auth.setup-oauth Google
/auth.review app/api/auth/*  # Always review security
```

### 5. Use OpenAPI When Available

```bash
# Instead of manual creation:
/api-client.from-openapi https://api.example.com/openapi.json
# Type-safe, auto-generated, always in sync
```

---

## Skill Conventions

### Naming Pattern
```
{agent-domain}.{action}

Examples:
- auth.setup-oauth
- db.review
- fastapi.create-endpoint
- nextjs.create-component
- api-client.scaffold
```

### Input Format
```bash
/{skill-name} {description or path} [options]

Examples:
/auth.setup-oauth Google OAuth for Next.js app
/db.review prisma/schema.prisma --focus performance
/fastapi.create-endpoint POST /api/users with email validation
```

### Output Format

Every skill provides:
1. ✅ **Success summary** - What was created/done
2. 📁 **Files created/modified** - Exact paths
3. 🔧 **Configuration needed** - Environment variables, setup steps
4. 🧪 **Testing instructions** - How to verify
5. 📚 **Documentation** - Usage examples
6. ⚠️ **Warnings** - Security notes, gotchas
7. 🔄 **Next steps** - Suggested handoffs

---

## Environment Variables

Most skills require environment variables for secrets:

### Authentication
```bash
# OAuth
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
GITHUB_CLIENT_ID=...
GITHUB_CLIENT_SECRET=...

# JWT
JWT_SECRET=...
JWT_REFRESH_SECRET=...
JWT_ISSUER=https://api.example.com
JWT_AUDIENCE=https://app.example.com
```

### Database
```bash
DATABASE_URL=postgresql://user:pass@localhost:5432/db
REDIS_URL=redis://localhost:6379
```

### API Clients
```bash
STRIPE_API_KEY=sk_test_...
SENDGRID_API_KEY=SG....
OPENAI_API_KEY=sk-...
```

---

## Troubleshooting

### Skill not found
```bash
# List all available skills
ls .claude/skills/*.md

# Check agent configuration
cat .claude/agents/{agent-name}.md
```

### Skill fails with error
```bash
# Check logs
# Skills will show detailed error messages

# Common issues:
- Missing environment variables
- File permissions
- Invalid arguments
```

### Wrong output
```bash
# Provide more context in your prompt:
/auth.setup-oauth Google OAuth for Next.js app with PKCE flow

# Instead of just:
/auth.setup-oauth Google
```

---

## Contributing New Skills

To create a new skill:

1. **Create skill file**: `.claude/skills/{agent-domain}.{action}.md`

2. **Add frontmatter**:
   ```yaml
   ---
   description: Brief description
   handoffs:
     - label: Related Action
       agent: related-skill
       prompt: Suggested next step
   ---
   ```

3. **Document usage**:
   - User input parsing
   - Task description
   - Implementation examples
   - Execution template
   - Output format

4. **Test the skill**:
   ```bash
   /{your-new-skill} test arguments
   ```

5. **Update this guide**: Add to relevant section

---

## Related Documentation

- **Agents**: `.claude/agents/*.md` - Agent definitions and capabilities
- **Commands**: `.claude/commands/sp.*.md` - Spec-Driven Development commands
- **Templates**: `.specify/templates/*.md` - Document templates
- **Project Rules**: `CLAUDE.md` - Project-specific guidelines

---

## Support

### Getting Help

1. **Check skill documentation**: `.claude/skills/{skill-name}.md`
2. **Check agent capabilities**: `.claude/agents/{agent-name}.md`
3. **Review examples**: See "Common Workflows" section above

### Reporting Issues

- Skill not working as expected?
- Missing a needed skill?
- Suggestion for improvement?

Document:
- Skill name and arguments used
- Expected vs actual behavior
- Error messages (if any)
- Relevant file paths

---

## Quick Reference Card

```
┌─────────────────────────────────────────────────┐
│              SKILLS QUICK REFERENCE             │
├─────────────────────────────────────────────────┤
│                                                 │
│  🔐 AUTH                                        │
│  /auth.setup-oauth {provider}                  │
│  /auth.setup-jwt                               │
│  /auth.review {path}                           │
│                                                 │
│  🗄️  DATABASE                                   │
│  /db.design {domain}                           │
│  /db.review {schema-path}                      │
│  /db.optimize                                  │
│                                                 │
│  ⚡ FASTAPI                                      │
│  /fastapi.create-endpoint {method} {path}      │
│  /fastapi.create-crud {resource}               │
│                                                 │
│  ⚛️  NEXT.JS                                     │
│  /nextjs.create-component {name}               │
│  /nextjs.create-page {route}                   │
│                                                 │
│  🌐 API CLIENT                                  │
│  /api-client.scaffold {api-name}               │
│  /api-client.from-openapi {spec-url}           │
│  /api-client.review {path}                     │
│                                                 │
└─────────────────────────────────────────────────┘
```

---

**Total Skills**: 30+
**Agents**: 8
**Coverage**: Full-stack (Database → Backend → Frontend → Integration → Security)

Start building with skills today! 🚀
