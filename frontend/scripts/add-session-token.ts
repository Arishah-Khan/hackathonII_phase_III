import { neon } from '@neondatabase/serverless';
import * as dotenv from 'dotenv';

dotenv.config();

async function addSessionToken() {
  const sql = neon(process.env.DATABASE_URL!);

  console.log('Adding token field to session table...');

  try {
    await sql`
      ALTER TABLE "session"
      ADD COLUMN IF NOT EXISTS "token" TEXT UNIQUE
    `;
    console.log('✓ Added token field to session table');

    // Make token NOT NULL with a default for existing rows
    await sql`
      UPDATE "session"
      SET "token" = gen_random_uuid()::text
      WHERE "token" IS NULL
    `;

    await sql`
      ALTER TABLE "session"
      ALTER COLUMN "token" SET NOT NULL
    `;
    console.log('✓ Set token field as NOT NULL');

    console.log('\n✓ Session table updated successfully!');
  } catch (error) {
    console.error('Error updating session table:', error);
    throw error;
  }
}

addSessionToken()
  .then(() => process.exit(0))
  .catch((err) => {
    console.error(err);
    process.exit(1);
  });
