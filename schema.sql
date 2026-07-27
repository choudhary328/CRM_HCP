-- ============================================================
-- AI-First CRM HCP Module — PostgreSQL Schema
-- Run this to initialize the database manually
-- (Tables are also auto-created by SQLAlchemy on startup)
-- ============================================================

-- Create database (run as postgres superuser)
-- CREATE DATABASE crm_hcp;
-- CREATE USER crm_user WITH PASSWORD 'crm_password';
-- GRANT ALL PRIVILEGES ON DATABASE crm_hcp TO crm_user;

-- ── HCP Table ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS hcp (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(255) NOT NULL,
    specialty   VARCHAR(255),
    hospital    VARCHAR(255),
    email       VARCHAR(255) UNIQUE,
    phone       VARCHAR(50),
    notes       TEXT,
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    updated_at  TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_hcp_name ON hcp (name);

-- ── Interactions Table ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS interactions (
    id                  SERIAL PRIMARY KEY,
    hcp_id              INTEGER REFERENCES hcp(id) ON DELETE SET NULL,
    hcp_name            VARCHAR(255),           -- Denormalized for quick access
    interaction_type    VARCHAR(100) DEFAULT 'Meeting',
    interaction_date    DATE,
    interaction_time    TIME,
    attendees           TEXT[],
    topics_discussed    TEXT,
    materials_shared    TEXT[],
    samples_distributed TEXT[],
    sentiment           VARCHAR(50),            -- positive | neutral | negative
    outcomes            TEXT,
    follow_up_actions   TEXT,
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_interactions_hcp_id   ON interactions (hcp_id);
CREATE INDEX IF NOT EXISTS idx_interactions_date      ON interactions (interaction_date);
CREATE INDEX IF NOT EXISTS idx_interactions_sentiment ON interactions (sentiment);

-- ── Chat History Table ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS chat_history (
    id                  SERIAL PRIMARY KEY,
    session_id          VARCHAR(100),
    user_message        TEXT NOT NULL,
    assistant_message   TEXT,
    tool_used           VARCHAR(100),
    tool_input          JSONB,
    tool_output         JSONB,
    form_data_snapshot  JSONB,
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_chat_history_session ON chat_history (session_id);
CREATE INDEX IF NOT EXISTS idx_chat_history_tool    ON chat_history (tool_used);

-- ── Seed Demo HCP Data ─────────────────────────────────────────
INSERT INTO hcp (name, specialty, hospital, email, phone, notes) VALUES
    ('Dr. Sarah Smith',    'Cardiology',       'City General Hospital',      's.smith@citygeneral.com',   '+1-555-0101', 'Key opinion leader. Interested in lipid-lowering agents.'),
    ('Dr. John Williams',  'Internal Medicine','Metropolitan Medical Center', 'j.williams@metro-med.com',  '+1-555-0202', 'High-volume prescriber. Prefers data-driven discussions.'),
    ('Dr. Emily Johnson',  'Oncology',         'Regional Cancer Center',      'e.johnson@rcc.org',         '+1-555-0303', 'Specialist in targeted therapies. Active in research.'),
    ('Dr. Michael Chen',   'Rheumatology',     'University Hospital',         'm.chen@univ-hospital.edu',  '+1-555-0404', 'Interested in biologic therapies. Published researcher.')
ON CONFLICT (email) DO NOTHING;
