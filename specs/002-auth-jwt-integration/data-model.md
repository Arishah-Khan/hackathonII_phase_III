#### User Entity
- **Fields:**
  - `id`: string (unique identifier from Better Auth)
  - `email`: string (user's email address)
  - `created_at`: timestamp
  - `updated_at`: timestamp

#### Task Entity (unchanged from existing)
- **Fields:**
  - `id`: integer (primary key)
  - `title`: string
  - `description`: string (optional)
  - `completed`: boolean
  - `user_id`: string (foreign key to User.id)
  - `created_at`: timestamp
  - `updated_at`: timestamp
- **Relationships:**
  - Belongs to one User
- **Validation:**
  - Title is required
  - User_id must match authenticated user