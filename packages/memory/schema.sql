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

CREATE TABLE IF NOT EXISTS episodic_turns (
    id BIGSERIAL PRIMARY KEY,
    learner_id TEXT NOT NULL REFERENCES learners(id) ON DELETE CASCADE,
    concept_id TEXT NOT NULL,
    learner_message TEXT NOT NULL,
    tutor_reply TEXT NOT NULL,
    signal TEXT NOT NULL,
    correct BOOLEAN NOT NULL,
    mastery_after DOUBLE PRECISION NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS episodic_turns_learner_idx
    ON episodic_turns (learner_id, created_at);
