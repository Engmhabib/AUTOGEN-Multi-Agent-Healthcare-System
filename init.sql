-- Healthcare Multi-Agent Workflow Database (Optional for Demo)
-- Simple schema for workflow session tracking

-- Create workflow sessions table
CREATE TABLE IF NOT EXISTS workflow_sessions (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) UNIQUE NOT NULL,
    patient_id VARCHAR(255) NOT NULL,
    workflow_id VARCHAR(255) NOT NULL DEFAULT 'healthcare_discharge_summary',
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    progress FLOAT DEFAULT 0.0,
    current_step VARCHAR(255),
    result TEXT,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

-- Create simple audit log for tracking
CREATE TABLE IF NOT EXISTS workflow_logs (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255),
    agent_name VARCHAR(255),
    action VARCHAR(255) NOT NULL,
    message TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_sessions_session_id ON workflow_sessions(session_id);
CREATE INDEX IF NOT EXISTS idx_sessions_patient_id ON workflow_sessions(patient_id);
CREATE INDEX IF NOT EXISTS idx_sessions_status ON workflow_sessions(status);
CREATE INDEX IF NOT EXISTS idx_logs_session_id ON workflow_logs(session_id);

-- Sample data for testing
INSERT INTO workflow_sessions (session_id, patient_id, status, progress, result) VALUES
('demo-session-001', 'patient_123', 'completed', 100.0, 'Discharge summary generated successfully for John Doe'),
('demo-session-002', 'patient_456', 'completed', 100.0, 'Discharge summary generated successfully for Jane Smith'),
('demo-session-003', 'patient_789', 'in_progress', 75.0, NULL)
ON CONFLICT (session_id) DO NOTHING;

