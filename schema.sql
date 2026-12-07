CREATE TABLE IF NOT EXISTS applications (
    application_id TEXT PRIMARY KEY,
    role TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('pending', 'open', 'closed')),
    submitted_date TEXT NOT NULL,
    reviewer_role TEXT NOT NULL
);
