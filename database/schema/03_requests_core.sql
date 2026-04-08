BEGIN;

CREATE SEQUENCE IF NOT EXISTS requests_request_reg_num_seq
    START WITH 1
    INCREMENT BY 1;

CREATE OR REPLACE FUNCTION generate_request_registration_number()
RETURNS VARCHAR(30) AS $$
DECLARE
    next_number BIGINT;
BEGIN
    next_number := nextval('requests_request_reg_num_seq');

    RETURN 'REQ-'
        || TO_CHAR(NOW(), 'YYYY')
        || '-'
        || LPAD(next_number::TEXT, 6, '0');
END;
$$ LANGUAGE plpgsql;

CREATE TABLE IF NOT EXISTS requests_request (
    id BIGSERIAL PRIMARY KEY,
    registration_number VARCHAR(30) NOT NULL UNIQUE
        DEFAULT generate_request_registration_number(),

    contractor_id BIGINT NOT NULL,
    category_id BIGINT NOT NULL,
    priority_id BIGINT NOT NULL,
    status_id BIGINT NOT NULL,

    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,

    created_by_id BIGINT NOT NULL,
    assigned_to_id BIGINT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deadline TIMESTAMPTZ,
    closed_at TIMESTAMPTZ,

    CONSTRAINT fk_requests_request_contractor
        FOREIGN KEY (contractor_id)
        REFERENCES contractors_contractor (id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_requests_request_category
        FOREIGN KEY (category_id)
        REFERENCES references_request_category (id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_requests_request_priority
        FOREIGN KEY (priority_id)
        REFERENCES references_request_priority (id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_requests_request_status
        FOREIGN KEY (status_id)
        REFERENCES references_request_status (id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_requests_request_title_not_blank
        CHECK (LENGTH(BTRIM(title)) > 0),

    CONSTRAINT chk_requests_request_description_not_blank
        CHECK (LENGTH(BTRIM(description)) > 0),

    CONSTRAINT chk_requests_request_closed_at
        CHECK (
            closed_at IS NULL
            OR closed_at >= created_at
        ),

    CONSTRAINT chk_requests_request_deadline
        CHECK (
            deadline IS NULL
            OR deadline >= created_at
        )
);

CREATE TABLE IF NOT EXISTS requests_request_history (
    id BIGSERIAL PRIMARY KEY,
    request_id BIGINT NOT NULL,
    changed_by_id BIGINT NOT NULL,
    old_status_id BIGINT,
    new_status_id BIGINT NOT NULL,
    comment TEXT,
    changed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_requests_request_history_request
        FOREIGN KEY (request_id)
        REFERENCES requests_request (id)
        ON DELETE CASCADE,

    CONSTRAINT fk_requests_request_history_old_status
        FOREIGN KEY (old_status_id)
        REFERENCES references_request_status (id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_requests_request_history_new_status
        FOREIGN KEY (new_status_id)
        REFERENCES references_request_status (id)
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS requests_request_comment (
    id BIGSERIAL PRIMARY KEY,
    request_id BIGINT NOT NULL,
    author_id BIGINT NOT NULL,
    text TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_requests_request_comment_request
        FOREIGN KEY (request_id)
        REFERENCES requests_request (id)
        ON DELETE CASCADE,

    CONSTRAINT chk_requests_request_comment_text_not_blank
        CHECK (LENGTH(BTRIM(text)) > 0)
);

CREATE TABLE IF NOT EXISTS requests_request_attachment (
    id BIGSERIAL PRIMARY KEY,
    request_id BIGINT NOT NULL,
    original_name VARCHAR(255) NOT NULL,
    stored_file_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size BIGINT,
    mime_type VARCHAR(150),
    uploaded_by_id BIGINT NOT NULL,
    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_requests_request_attachment_request
        FOREIGN KEY (request_id)
        REFERENCES requests_request (id)
        ON DELETE CASCADE,

    CONSTRAINT chk_requests_request_attachment_original_name
        CHECK (LENGTH(BTRIM(original_name)) > 0),

    CONSTRAINT chk_requests_request_attachment_stored_file_name
        CHECK (LENGTH(BTRIM(stored_file_name)) > 0),

    CONSTRAINT chk_requests_request_attachment_file_path
        CHECK (LENGTH(BTRIM(file_path)) > 0),

    CONSTRAINT chk_requests_request_attachment_file_size
        CHECK (
            file_size IS NULL
            OR file_size >= 0
        )
);

CREATE INDEX IF NOT EXISTS idx_requests_request_contractor_id
    ON requests_request (contractor_id);

CREATE INDEX IF NOT EXISTS idx_requests_request_category_id
    ON requests_request (category_id);

CREATE INDEX IF NOT EXISTS idx_requests_request_priority_id
    ON requests_request (priority_id);

CREATE INDEX IF NOT EXISTS idx_requests_request_status_id
    ON requests_request (status_id);

CREATE INDEX IF NOT EXISTS idx_requests_request_created_by_id
    ON requests_request (created_by_id);

CREATE INDEX IF NOT EXISTS idx_requests_request_assigned_to_id
    ON requests_request (assigned_to_id);

CREATE INDEX IF NOT EXISTS idx_requests_request_created_at
    ON requests_request (created_at);

CREATE INDEX IF NOT EXISTS idx_requests_request_updated_at
    ON requests_request (updated_at);

CREATE INDEX IF NOT EXISTS idx_requests_request_deadline
    ON requests_request (deadline);

CREATE INDEX IF NOT EXISTS idx_requests_request_closed_at
    ON requests_request (closed_at);

CREATE INDEX IF NOT EXISTS idx_requests_request_status_deadline
    ON requests_request (status_id, deadline);

CREATE INDEX IF NOT EXISTS idx_requests_request_assigned_status
    ON requests_request (assigned_to_id, status_id);

CREATE INDEX IF NOT EXISTS idx_requests_request_contractor_created_at
    ON requests_request (contractor_id, created_at);

CREATE INDEX IF NOT EXISTS idx_requests_request_priority_status
    ON requests_request (priority_id, status_id);

CREATE INDEX IF NOT EXISTS idx_requests_request_history_request_id
    ON requests_request_history (request_id);

CREATE INDEX IF NOT EXISTS idx_requests_request_history_changed_by_id
    ON requests_request_history (changed_by_id);

CREATE INDEX IF NOT EXISTS idx_requests_request_history_changed_at
    ON requests_request_history (changed_at);

CREATE INDEX IF NOT EXISTS idx_requests_request_history_new_status_id
    ON requests_request_history (new_status_id);

CREATE INDEX IF NOT EXISTS idx_requests_request_comment_request_id
    ON requests_request_comment (request_id);

CREATE INDEX IF NOT EXISTS idx_requests_request_comment_author_id
    ON requests_request_comment (author_id);

CREATE INDEX IF NOT EXISTS idx_requests_request_comment_created_at
    ON requests_request_comment (created_at);

CREATE INDEX IF NOT EXISTS idx_requests_request_attachment_request_id
    ON requests_request_attachment (request_id);

CREATE INDEX IF NOT EXISTS idx_requests_request_attachment_uploaded_by_id
    ON requests_request_attachment (uploaded_by_id);

CREATE INDEX IF NOT EXISTS idx_requests_request_attachment_uploaded_at
    ON requests_request_attachment (uploaded_at);

CREATE INDEX IF NOT EXISTS idx_requests_request_title_lower
    ON requests_request (LOWER(title));

DROP TRIGGER IF EXISTS trg_requests_request_updated_at ON requests_request;
CREATE TRIGGER trg_requests_request_updated_at
BEFORE UPDATE ON requests_request
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

COMMIT;