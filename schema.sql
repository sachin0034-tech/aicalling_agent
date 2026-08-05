-- Run this in the Supabase SQL Editor to create the call_records table.

CREATE TABLE IF NOT EXISTS call_records (
  id                  UUID        DEFAULT gen_random_uuid() PRIMARY KEY,
  created_at          TIMESTAMPTZ DEFAULT NOW(),
  hospital_name       TEXT        NOT NULL,
  phone_number        TEXT        NOT NULL,
  vapi_call_id        TEXT        UNIQUE NOT NULL,
  call_type           TEXT        DEFAULT 'discovery',  -- 'discovery' | 'followup'
  is_person_available BOOLEAN,
  person_name         TEXT,
  person_role         TEXT,
  raw_transcript      TEXT,
  ai_summary          TEXT,
  analysis_status     TEXT        DEFAULT 'pending',    -- 'pending' | 'done' | 'scheduled'
  meeting_date        TEXT,
  meeting_time        TEXT,
  origin_call_id      UUID        REFERENCES call_records(id)
);

-- Index for fast lookups by VAPI call ID
CREATE INDEX IF NOT EXISTS idx_call_records_vapi_call_id ON call_records(vapi_call_id);
CREATE INDEX IF NOT EXISTS idx_call_records_created_at  ON call_records(created_at DESC);
