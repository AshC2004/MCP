-- Migration: create sample_data table
CREATE TABLE IF NOT EXISTS sample_data (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Insert a demo row if none exist
INSERT INTO sample_data (name)
SELECT 'demo row'
WHERE NOT EXISTS (SELECT 1 FROM sample_data LIMIT 1);
