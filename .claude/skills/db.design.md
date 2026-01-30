---
description: Design a new database schema from business requirements with normalization, indexes, and constraints
handoffs:
  - label: Review Schema
    agent: db.review
    prompt: Review the designed schema for issues
  - label: Create Migration
    agent: db.migrate
    prompt: Create migration scripts for the schema
---

## User Input

```text
$ARGUMENTS
```

Parse arguments for:
- Business domain (e-commerce, social media, CRM, etc.)
- Key entities and relationships
- Expected data volume
- Query patterns
- Performance requirements

If missing, use AskUserQuestion:
1. What is the business domain?
2. What are the main entities? (users, products, orders, etc.)
3. What are the key relationships?
4. Expected data volume? (thousands, millions, billions)
5. Main query patterns? (read-heavy, write-heavy, balanced)

## Task

Design a comprehensive, normalized database schema that follows best practices.

## Schema Design Process

### 1. Entity Identification

Identify core entities from requirements:
- **Users**: People who interact with the system
- **Products**: Items being managed
- **Orders**: Transactions or events
- **Relationships**: How entities connect

### 2. Normalization (3NF Minimum)

Apply normal forms systematically:

**1NF** - Atomic values, no repeating groups:
```sql
-- ❌ Bad: Repeating groups
CREATE TABLE orders (
  id UUID,
  product_1 TEXT,
  product_2 TEXT,
  product_3 TEXT
);

-- ✅ Good: Separate table
CREATE TABLE order_items (
  id UUID,
  order_id UUID,
  product_id UUID
);
```

**2NF** - No partial dependencies:
```sql
-- ❌ Bad: product_name depends on product_id, not (order_id, product_id)
CREATE TABLE order_items (
  order_id UUID,
  product_id UUID,
  product_name TEXT,
  PRIMARY KEY (order_id, product_id)
);

-- ✅ Good: Product data in products table
CREATE TABLE order_items (
  order_id UUID,
  product_id UUID REFERENCES products(id),
  PRIMARY KEY (order_id, product_id)
);
```

**3NF** - No transitive dependencies:
```sql
-- ❌ Bad: city depends on postal_code, not user_id
CREATE TABLE users (
  id UUID,
  postal_code TEXT,
  city TEXT
);

-- ✅ Good: Separate postal codes table
CREATE TABLE postal_codes (
  code TEXT PRIMARY KEY,
  city TEXT,
  region TEXT
);
```

### 3. Complete Schema Example (E-commerce)

```sql
-- Users table
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  first_name TEXT NOT NULL,
  last_name TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  deleted_at TIMESTAMPTZ,

  CONSTRAINT email_format CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$')
);

-- Products table
CREATE TABLE products (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  description TEXT,
  price DECIMAL(10, 2) NOT NULL,
  stock_quantity INTEGER NOT NULL DEFAULT 0,
  category_id UUID REFERENCES categories(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT positive_price CHECK (price >= 0),
  CONSTRAINT non_negative_stock CHECK (stock_quantity >= 0)
);

-- Orders table
CREATE TABLE orders (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  status TEXT NOT NULL DEFAULT 'pending',
  total_amount DECIMAL(10, 2) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT valid_status CHECK (status IN ('pending', 'paid', 'shipped', 'delivered', 'cancelled'))
);

-- Order items (junction table)
CREATE TABLE order_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  order_id UUID NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
  product_id UUID NOT NULL REFERENCES products(id),
  quantity INTEGER NOT NULL,
  unit_price DECIMAL(10, 2) NOT NULL,

  CONSTRAINT positive_quantity CHECK (quantity > 0),
  CONSTRAINT positive_price CHECK (unit_price >= 0),
  UNIQUE (order_id, product_id)
);

-- Addresses table
CREATE TABLE addresses (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  type TEXT NOT NULL,
  street TEXT NOT NULL,
  city TEXT NOT NULL,
  postal_code TEXT NOT NULL,
  country TEXT NOT NULL,
  is_default BOOLEAN DEFAULT FALSE,

  CONSTRAINT valid_type CHECK (type IN ('billing', 'shipping'))
);
```

### 4. Indexes Strategy

```sql
-- Primary key indexes (automatic)
-- Additional indexes for common queries

-- User lookups by email
CREATE INDEX idx_users_email ON users(email) WHERE deleted_at IS NULL;

-- Product searches
CREATE INDEX idx_products_category ON products(category_id) WHERE deleted_at IS NULL;
CREATE INDEX idx_products_name_trgm ON products USING gin(name gin_trgm_ops); -- Full-text search

-- Order queries
CREATE INDEX idx_orders_user_status ON orders(user_id, status);
CREATE INDEX idx_orders_created_at ON orders(created_at DESC);

-- Order items lookups
CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);

-- Addresses
CREATE INDEX idx_addresses_user ON addresses(user_id) WHERE is_default = TRUE;

-- Composite index for common query
CREATE INDEX idx_orders_user_created ON orders(user_id, created_at DESC);
```

### 5. Constraints and Data Integrity

```sql
-- Check constraints
ALTER TABLE products ADD CONSTRAINT valid_price_range
  CHECK (price BETWEEN 0.01 AND 999999.99);

-- Unique constraints
ALTER TABLE users ADD CONSTRAINT unique_active_email
  UNIQUE (email) WHERE deleted_at IS NULL;

-- Foreign key constraints with cascading
ALTER TABLE order_items
  ADD CONSTRAINT fk_order_cascade
  FOREIGN KEY (order_id) REFERENCES orders(id)
  ON DELETE CASCADE;

-- Exclusion constraints (PostgreSQL)
CREATE EXTENSION btree_gist;
ALTER TABLE reservations ADD CONSTRAINT no_overlap
  EXCLUDE USING gist (resource_id WITH =, timerange WITH &&);
```

### 6. Audit and Soft Deletes

```sql
-- Audit columns (add to all tables)
created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
created_by UUID REFERENCES users(id),
updated_by UUID REFERENCES users(id),

-- Soft delete
deleted_at TIMESTAMPTZ,

-- Trigger for updated_at
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER users_updated_at
  BEFORE UPDATE ON users
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at();
```

## Design Deliverables

1. **ERD (Entity-Relationship Diagram)**:
   ```
   users (1) ──< (N) orders
   orders (1) ──< (N) order_items
   order_items (N) ──> (1) products
   products (N) ──> (1) categories
   users (1) ──< (N) addresses
   ```

2. **Data Dictionary**:
   | Table | Column | Type | Nullable | Description |
   |-------|--------|------|----------|-------------|
   | users | id | UUID | NO | Primary key |
   | users | email | TEXT | NO | Unique email |
   | ... | ... | ... | ... | ... |

3. **Index Strategy Document**:
   - List all indexes
   - Justify each with query pattern
   - Estimate impact on write performance

4. **Migration Scripts**: See `db.migrate` skill

## Performance Considerations

1. **Partitioning** (for large tables):
   ```sql
   CREATE TABLE orders (
     id UUID,
     created_at TIMESTAMPTZ,
     ...
   ) PARTITION BY RANGE (created_at);

   CREATE TABLE orders_2024_q1 PARTITION OF orders
     FOR VALUES FROM ('2024-01-01') TO ('2024-04-01');
   ```

2. **Denormalization** (justified cases):
   ```sql
   -- Cache computed values for performance
   ALTER TABLE orders ADD COLUMN item_count INTEGER;
   ALTER TABLE orders ADD COLUMN total_amount DECIMAL(10, 2);

   -- Keep denormalized data in sync with trigger
   ```

## Security

```sql
-- Row-Level Security (RLS)
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;

CREATE POLICY user_orders ON orders
  FOR SELECT
  USING (user_id = current_setting('app.user_id')::UUID);

-- Column-level encryption
CREATE EXTENSION pgcrypto;
ALTER TABLE users ADD COLUMN ssn_encrypted BYTEA;
```

## Execution

Use Task tool with subagent_type='database-schema-agent':

```
Design a database schema for {DOMAIN}.

Requirements:
1. Identify entities: {ENTITIES}
2. Normalize to at least 3NF
3. Define all relationships and cardinality
4. Add constraints (CHECK, UNIQUE, FK)
5. Design index strategy for queries: {QUERY_PATTERNS}
6. Include audit columns (created_at, updated_at)
7. Add soft delete support
8. Consider expected volume: {DATA_VOLUME}
9. Include data dictionary
10. Provide complete DDL

Optimize for: {read-heavy / write-heavy / balanced}

Reference .claude/agents/database-schema-agent.md for best practices.
```

Create PHR:
- Stage: misc or feature-specific
- Title: "Design {DOMAIN} Database Schema"
