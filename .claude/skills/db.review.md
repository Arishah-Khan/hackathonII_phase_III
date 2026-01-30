---
description: Review existing database schema for normalization, performance, security, and best practices
handoffs:
  - label: Optimize Schema
    agent: db.optimize
    prompt: Optimize the schema based on review findings
  - label: Create Migration
    agent: db.migrate
    prompt: Create migration scripts to fix schema issues
---

## User Input

```text
$ARGUMENTS
```

Parse arguments for:
- Path to schema files or database connection
- Database type (PostgreSQL, MySQL, etc.)
- Expected data volume
- Main query patterns

## Task

Perform comprehensive database schema review against best practices, normalization theory, and performance considerations.

## Schema Review Checklist

### 1. Normalization Analysis

**Check Normal Forms**:
- [ ] **1NF**: All columns contain atomic values
- [ ] **2NF**: No partial dependencies
- [ ] **3NF**: No transitive dependencies
- [ ] **BCNF**: No anomalies from functional dependencies

**Common Violations**:

```sql
-- ❌ Violates 1NF: Comma-separated values
CREATE TABLE orders (
  id UUID,
  product_ids TEXT -- "prod1,prod2,prod3"
);

-- ✅ Fixed: Junction table
CREATE TABLE order_items (
  order_id UUID,
  product_id UUID
);

-- ❌ Violates 2NF: Partial dependency
CREATE TABLE order_items (
  order_id UUID,
  product_id UUID,
  product_name TEXT, -- Depends only on product_id
  PRIMARY KEY (order_id, product_id)
);

-- ✅ Fixed: Move to products table

-- ❌ Violates 3NF: Transitive dependency
CREATE TABLE employees (
  id UUID,
  department_id UUID,
  department_name TEXT -- Depends on department_id
);

-- ✅ Fixed: Separate departments table
```

### 2. Data Type Review

**Check for Optimal Types**:
- [ ] Using appropriate types for data (UUID vs BIGINT for IDs)
- [ ] DECIMAL for money (not FLOAT)
- [ ] TIMESTAMPTZ for timestamps (not TIMESTAMP)
- [ ] TEXT vs VARCHAR (prefer TEXT in PostgreSQL)
- [ ] ENUM vs foreign key for fixed values
- [ ] JSON/JSONB used appropriately

```sql
-- ❌ Wrong types
CREATE TABLE products (
  id SERIAL,                     -- Use UUID or BIGINT
  price FLOAT,                   -- Use DECIMAL for money
  created_at TIMESTAMP,          -- Use TIMESTAMPTZ
  status VARCHAR(20),            -- Use ENUM or CHECK constraint
  metadata TEXT                  -- Consider JSONB
);

-- ✅ Correct types
CREATE TABLE products (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  price DECIMAL(10, 2) NOT NULL CHECK (price >= 0),
  created_at TIMESTAMPTZ DEFAULT NOW(),
  status TEXT NOT NULL CHECK (status IN ('active', 'inactive')),
  metadata JSONB DEFAULT '{}'::jsonb
);
```

### 3. Indexing Strategy Review

**Verify Index Coverage**:
- [ ] Primary keys indexed (automatic)
- [ ] Foreign keys indexed
- [ ] WHERE clause columns indexed
- [ ] ORDER BY columns indexed
- [ ] Composite indexes for multi-column queries
- [ ] No redundant or unused indexes

```sql
-- ❌ Missing indexes
CREATE TABLE orders (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),  -- No index!
  status TEXT,
  created_at TIMESTAMPTZ
);

-- Common query is slow without index:
SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC;

-- ✅ Proper indexes
CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_orders_created_at ON orders(created_at DESC);

-- ✅ Even better: Composite index for the query
CREATE INDEX idx_orders_user_created ON orders(user_id, created_at DESC);

-- ❌ Redundant indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_email_name ON users(email, name); -- Redundant for email-only queries
```

**Specialized Indexes**:
```sql
-- Full-text search
CREATE INDEX idx_products_name_fts ON products USING gin(to_tsvector('english', name));

-- Partial index (more efficient)
CREATE INDEX idx_active_users ON users(email) WHERE deleted_at IS NULL;

-- Expression index
CREATE INDEX idx_users_lower_email ON users(LOWER(email));
```

### 4. Constraints & Data Integrity

**Check Constraint Coverage**:
- [ ] Primary keys defined
- [ ] Foreign keys with proper ON DELETE/UPDATE
- [ ] NOT NULL for required fields
- [ ] CHECK constraints for business rules
- [ ] UNIQUE constraints for unique values
- [ ] DEFAULT values where appropriate

```sql
-- ❌ Missing constraints
CREATE TABLE products (
  id UUID,                          -- No PRIMARY KEY
  category_id UUID,                 -- No FOREIGN KEY
  price DECIMAL(10, 2),            -- Should be NOT NULL and CHECK >= 0
  stock_quantity INTEGER,           -- Could be negative!
  status TEXT                       -- Any value allowed
);

-- ✅ Proper constraints
CREATE TABLE products (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  category_id UUID NOT NULL REFERENCES categories(id) ON DELETE RESTRICT,
  price DECIMAL(10, 2) NOT NULL CHECK (price >= 0),
  stock_quantity INTEGER NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'active', 'archived')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

### 5. Nullability Review

**Evaluate NULL Usage**:
- [ ] NOT NULL for required fields
- [ ] NULL has business meaning (vs empty string)
- [ ] No unnecessary nullable columns
- [ ] Nullable foreign keys handled correctly

```sql
-- ❌ Unclear null semantics
CREATE TABLE users (
  first_name TEXT,              -- NULL or empty string for no name?
  middle_name TEXT,             -- NULL means no middle name? Or unknown?
  last_name TEXT
);

-- ✅ Clear semantics
CREATE TABLE users (
  first_name TEXT NOT NULL,           -- Required
  middle_name TEXT,                   -- NULL = no middle name
  last_name TEXT NOT NULL,            -- Required
  bio TEXT DEFAULT ''                 -- Empty string = no bio yet
);
```

### 6. Naming Conventions

**Check Consistency**:
- [ ] Table names (plural vs singular)
- [ ] Column names (snake_case vs camelCase)
- [ ] Foreign key naming (user_id vs userId)
- [ ] Index naming convention
- [ ] Consistent timestamp columns

```sql
-- ❌ Inconsistent naming
CREATE TABLE User (                   -- Capitalized
  userId UUID,                        -- camelCase
  Email TEXT,                         -- Capitalized
  first_name TEXT,                    -- snake_case
  LastName TEXT,                      -- PascalCase
  CreatedAt TIMESTAMPTZ,
  update_time TIMESTAMPTZ
);

-- ✅ Consistent naming
CREATE TABLE users (
  id UUID PRIMARY KEY,
  email TEXT NOT NULL,
  first_name TEXT NOT NULL,
  last_name TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

### 7. Relationship Review

**Verify Relationships**:
- [ ] Cardinality correct (1:1, 1:N, M:N)
- [ ] Junction tables for M:N relationships
- [ ] Cascading deletes appropriate
- [ ] Self-referencing foreign keys handled

```sql
-- ❌ Wrong: Many-to-many without junction table
CREATE TABLE posts (
  id UUID,
  tag_ids UUID[]  -- Array of tag IDs (hard to query/maintain)
);

-- ✅ Correct: Junction table
CREATE TABLE post_tags (
  post_id UUID REFERENCES posts(id) ON DELETE CASCADE,
  tag_id UUID REFERENCES tags(id) ON DELETE CASCADE,
  PRIMARY KEY (post_id, tag_id)
);

-- ❌ Wrong: Cascade delete might not be desired
CREATE TABLE orders (
  user_id UUID REFERENCES users(id) ON DELETE CASCADE  -- Deletes all orders!
);

-- ✅ Correct: Prevent deletion or use RESTRICT
CREATE TABLE orders (
  user_id UUID REFERENCES users(id) ON DELETE RESTRICT
);
```

### 8. Performance Patterns

**Denormalization Review** (justify each case):
```sql
-- ✅ Justified denormalization: Avoid expensive aggregation
CREATE TABLE orders (
  id UUID,
  user_id UUID,
  total_amount DECIMAL(10, 2),    -- Denormalized (calculated from items)
  item_count INTEGER               -- Denormalized (count of items)
);

-- Keep in sync with trigger:
CREATE TRIGGER update_order_totals
  AFTER INSERT OR UPDATE OR DELETE ON order_items
  FOR EACH ROW
  EXECUTE FUNCTION recalculate_order_totals();
```

**Partitioning Review** (for large tables):
```sql
-- For time-series data or very large tables
CREATE TABLE events (
  id UUID,
  event_type TEXT,
  created_at TIMESTAMPTZ
) PARTITION BY RANGE (created_at);

CREATE TABLE events_2024_01 PARTITION OF events
  FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');
```

### 9. Security Review

**Check Security Measures**:
- [ ] Sensitive data encrypted (PII, PCI data)
- [ ] Row-level security (RLS) for multi-tenant
- [ ] Audit columns (who created/updated)
- [ ] Soft deletes for important data
- [ ] Password columns properly named (*_hash, not password)

```sql
-- ❌ Security issues
CREATE TABLE users (
  id UUID,
  password TEXT,                    -- Should be password_hash
  ssn TEXT,                         -- Unencrypted PII
  credit_card TEXT                  -- PCI data unencrypted!
);

-- ✅ Secure schema
CREATE TABLE users (
  id UUID PRIMARY KEY,
  password_hash TEXT NOT NULL,      -- Clear it's hashed
  ssn_encrypted BYTEA,              -- Encrypted
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_by UUID REFERENCES users(id),
  deleted_at TIMESTAMPTZ            -- Soft delete
);

-- Row-level security for multi-tenant
ALTER TABLE data ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON data
  USING (tenant_id = current_setting('app.tenant_id')::UUID);
```

### 10. Migration Safety

**Assess Change Impact**:
- [ ] No data loss in migrations
- [ ] Breaking changes documented
- [ ] Backfill scripts for new columns
- [ ] Rollback plan exists

## Review Output Format

```markdown
# Database Schema Review: {PROJECT}

**Reviewed**: {DATE}
**Database**: PostgreSQL 15
**Tables Reviewed**: 12
**Overall Grade**: B+

## Executive Summary
Schema is generally well-designed with proper normalization and constraints. Primary concerns are missing indexes for common queries and lack of audit columns.

## Critical Issues 🔴

1. **Missing Foreign Key Index** (orders.user_id)
   - **Table**: orders
   - **Issue**: Foreign key not indexed, causing slow JOINs
   - **Impact**: Query performance degrades as data grows
   - **Fix**:
   ```sql
   CREATE INDEX idx_orders_user_id ON orders(user_id);
   ```

## High Priority 🟡

1. **Normalization Violation** (order_items.product_name)
   - **Table**: order_items
   - **Issue**: product_name duplicates products.name (violates 2NF)
   - **Impact**: Data inconsistency if product name changes
   - **Fix**: Remove product_name, JOIN with products table

## Medium Priority 🟠

1. **Missing Audit Columns**
   - **Tables**: All tables
   - **Issue**: No created_by/updated_by tracking
   - **Impact**: Cannot audit who made changes
   - **Fix**: Add audit columns and triggers

## Low Priority / Enhancements 🟢

1. **Naming Consistency**
   - Mix of singular/plural table names
   - Recommend: Plural for all tables

## Performance Recommendations

1. Add composite index: `idx_orders_user_created ON orders(user_id, created_at DESC)`
2. Consider partitioning `events` table by created_at
3. Add partial index for active users: `WHERE deleted_at IS NULL`

## Security Recommendations

1. Encrypt PII columns (ssn, phone)
2. Implement row-level security for multi-tenant tables
3. Rename password columns to password_hash

## What's Working Well ✅

- Proper use of UUIDs for primary keys
- Appropriate constraints (CHECK, NOT NULL)
- Consistent snake_case naming for columns
- Foreign keys properly defined
```

## Execution

Use Task tool with subagent_type='database-schema-agent':

```
Review database schema for {PROJECT}.

Schema location: {FILE_PATH or CONNECTION_STRING}
Database type: {PostgreSQL/MySQL/etc.}
Expected volume: {VOLUME}
Query patterns: {PATTERNS}

Review for:
1. Normalization (1NF through BCNF)
2. Data types appropriateness
3. Indexing strategy
4. Constraints and integrity
5. Nullability correctness
6. Naming consistency
7. Relationships and cardinality
8. Performance patterns
9. Security measures
10. Migration safety

Output: Graded review with critical/high/medium/low issues and specific fixes.

Reference .claude/agents/database-schema-agent.md for best practices.
```

Create PHR:
- Stage: misc or feature-specific
- Title: "Review {PROJECT} Database Schema"
