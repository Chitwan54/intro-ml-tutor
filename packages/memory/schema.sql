CREATE TABLE IF NOT EXISTS learners (
    id TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS mastery (
    learner_id TEXT NOT NULL REFERENCES learners(id) ON DELETE CASCADE,
    concept_id TEXT NOT NULL,
    p_knows DOUBLE PRECISION NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (learner_id, concept_id)
);

CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    learner_id TEXT NOT NULL REFERENCES learners(id) ON DELETE CASCADE,
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ended_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS episodic_turns (
    id BIGSERIAL PRIMARY KEY,
    learner_id TEXT NOT NULL REFERENCES learners(id) ON DELETE CASCADE,
    session_id TEXT REFERENCES sessions(id) ON DELETE SET NULL,
    concept_id TEXT NOT NULL,
    learner_message TEXT NOT NULL,
    tutor_reply TEXT NOT NULL,
    signal TEXT NOT NULL,
    correct BOOLEAN NOT NULL,
    mastery_after DOUBLE PRECISION NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE episodic_turns
    ADD COLUMN IF NOT EXISTS session_id TEXT REFERENCES sessions(id) ON DELETE SET NULL;

CREATE INDEX IF NOT EXISTS episodic_turns_learner_idx
    ON episodic_turns (learner_id, created_at);

CREATE TABLE IF NOT EXISTS semantic_facts (
    id BIGSERIAL PRIMARY KEY,
    learner_id TEXT NOT NULL REFERENCES learners(id) ON DELETE CASCADE,
    kind TEXT NOT NULL,
    concept_id TEXT,
    summary TEXT NOT NULL,
    evidence_count INTEGER NOT NULL DEFAULT 1,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (learner_id, kind, concept_id, summary)
);

CREATE INDEX IF NOT EXISTS semantic_facts_learner_idx
    ON semantic_facts (learner_id, updated_at);
