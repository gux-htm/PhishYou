// Database initialization using sqlite3 package (with prebuilt binaries)
import sqlite3 from 'sqlite3';
import { mkdir, access } from 'fs/promises';
import { dirname } from 'path';
import { existsSync } from 'fs';

const dbPath = './data/phishyou.db';

console.log('🔧 Initializing PhishYou database with sqlite3...\n');

// Ensure data directory exists
const dataDir = dirname(dbPath);
if (!existsSync(dataDir)) {
  await mkdir(dataDir, { recursive: true });
  console.log('✓ Created data directory');
}

const db = new sqlite3.Database(dbPath, (err) => {
  if (err) {
    console.error('❌ Failed to connect to database:', err);
    process.exit(1);
  }
  console.log('✓ Connected to database');
});

// Promisify db.exec
const exec = (sql) => new Promise((resolve, reject) => {
  db.exec(sql, (err) => {
    if (err) reject(err);
    else resolve();
  });
});

try {
  // Enable foreign keys
  await exec('PRAGMA foreign_keys = ON');
  console.log('✓ Enabled foreign keys');

  // Create users table
  await exec(`
    CREATE TABLE IF NOT EXISTS users (
      id TEXT PRIMARY KEY,
      email TEXT UNIQUE NOT NULL,
      name TEXT NOT NULL,
      organization TEXT NOT NULL,
      role TEXT NOT NULL DEFAULT 'user',
      password_hash TEXT NOT NULL,
      password_salt TEXT NOT NULL,
      email_verified_at TEXT,
      email_verification_hash TEXT,
      email_verification_expires_at TEXT,
      created_at TEXT NOT NULL,
      last_login_at TEXT
    )
  `);
  console.log('✓ Created users table');

  // Create campaigns table
  await exec(`
    CREATE TABLE IF NOT EXISTS campaigns (
      id TEXT PRIMARY KEY,
      name TEXT NOT NULL,
      type TEXT,
      tier TEXT,
      status TEXT NOT NULL DEFAULT 'DRAFT',
      objective TEXT,
      description TEXT,
      organization_context TEXT,
      scenario_context TEXT,
      timing_context TEXT,
      sender_config TEXT,
      campaign_config TEXT,
      created_by TEXT,
      created_at TEXT NOT NULL,
      updated_at TEXT NOT NULL,
      started_at TEXT,
      completed_at TEXT,
      scheduled_at TEXT,
      FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
    )
  `);
  console.log('✓ Created campaigns table');

  // Create targets table
  await exec(`
    CREATE TABLE IF NOT EXISTS targets (
      id TEXT PRIMARY KEY,
      campaign_id TEXT NOT NULL,
      name TEXT,
      first_name TEXT,
      last_name TEXT,
      email TEXT NOT NULL,
      department TEXT,
      role TEXT,
      personal_context TEXT,
      status TEXT NOT NULL DEFAULT 'pending',
      resistance_score REAL,
      created_at TEXT NOT NULL,
      last_activity_at TEXT,
      sent_at TEXT,
      email_subject TEXT,
      email_body TEXT,
      FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE CASCADE
    )
  `);
  console.log('✓ Created targets table');

  // Create email_interactions table
  await exec(`
    CREATE TABLE IF NOT EXISTS email_interactions (
      id TEXT PRIMARY KEY,
      campaign_id TEXT NOT NULL,
      target_id TEXT NOT NULL,
      email_subject TEXT NOT NULL,
      email_content TEXT NOT NULL,
      personalization_factors TEXT,
      sent_at TEXT,
      delivered_at TEXT,
      opened_at TEXT,
      clicked_at TEXT,
      submitted_at TEXT,
      reported_at TEXT,
      user_agent TEXT,
      ip_address TEXT,
      FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE CASCADE,
      FOREIGN KEY (target_id) REFERENCES targets(id) ON DELETE CASCADE
    )
  `);
  console.log('✓ Created email_interactions table');

  // Create campaign_events table
  await exec(`
    CREATE TABLE IF NOT EXISTS campaign_events (
      id TEXT PRIMARY KEY,
      campaign_id TEXT NOT NULL,
      target_id TEXT,
      event_type TEXT NOT NULL,
      event_data TEXT,
      created_at TEXT NOT NULL,
      FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE CASCADE,
      FOREIGN KEY (target_id) REFERENCES targets(id) ON DELETE SET NULL
    )
  `);
  console.log('✓ Created campaign_events table');

  // Create indexes
  await exec('CREATE INDEX IF NOT EXISTS idx_targets_campaign ON targets(campaign_id)');
  await exec('CREATE INDEX IF NOT EXISTS idx_targets_email ON targets(email)');
  await exec('CREATE INDEX IF NOT EXISTS idx_interactions_campaign ON email_interactions(campaign_id)');
  await exec('CREATE INDEX IF NOT EXISTS idx_interactions_target ON email_interactions(target_id)');
  await exec('CREATE INDEX IF NOT EXISTS idx_events_campaign ON campaign_events(campaign_id)');
  await exec('CREATE INDEX IF NOT EXISTS idx_events_target ON campaign_events(target_id)');
  await exec('CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)');
  console.log('✓ Created indexes');

  db.close((err) => {
    if (err) {
      console.error('❌ Error closing database:', err);
      process.exit(1);
    }
    console.log('\n✅ Database initialized successfully!');
    console.log('📍 Database location: ./backend/data/phishyou.db');
    console.log('\n📊 Tables created:');
    console.log('  ✓ users');
    console.log('  ✓ campaigns');
    console.log('  ✓ targets');
    console.log('  ✓ email_interactions');
    console.log('  ✓ campaign_events');
    console.log('\n🎯 Indexes created for optimal performance\n');
    process.exit(0);
  });
} catch (error) {
  console.error('❌ Database initialization failed:', error);
  db.close();
  process.exit(1);
}
