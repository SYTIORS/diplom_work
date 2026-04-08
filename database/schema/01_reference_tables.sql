BEGIN;

CREATE TABLE IF NOT EXISTS accounts_role (
    id BIGSERIAL PRIMARY KEY,
    code VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_accounts_role_code
        CHECK (code ~ '^[a-z0-9_]+$')
);

CREATE TABLE IF NOT EXISTS references_request_category (
    id BIGSERIAL PRIMARY KEY,
    code VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(150) NOT NULL UNIQUE,
    description TEXT,
    sort_order INTEGER NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_references_request_category_code
        CHECK (code ~ '^[a-z0-9_]+$')
);

CREATE TABLE IF NOT EXISTS references_request_priority (
    id BIGSERIAL PRIMARY KEY,
    code VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    sort_order INTEGER NOT NULL DEFAULT 0,
    level_value INTEGER NOT NULL UNIQUE,
    color VARCHAR(20) NOT NULL DEFAULT '#6c757d',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_references_request_priority_code
        CHECK (code ~ '^[a-z0-9_]+$')
);

CREATE TABLE IF NOT EXISTS references_request_status (
    id BIGSERIAL PRIMARY KEY,
    code VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    sort_order INTEGER NOT NULL DEFAULT 0,
    color VARCHAR(20) NOT NULL DEFAULT '#6c757d',
    is_final BOOLEAN NOT NULL DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_references_request_status_code
        CHECK (code ~ '^[a-z0-9_]+$')
);

CREATE INDEX IF NOT EXISTS idx_accounts_role_is_active
    ON accounts_role (is_active);

CREATE INDEX IF NOT EXISTS idx_references_request_category_is_active
    ON references_request_category (is_active);

CREATE INDEX IF NOT EXISTS idx_references_request_category_sort_order
    ON references_request_category (sort_order);

CREATE INDEX IF NOT EXISTS idx_references_request_priority_is_active
    ON references_request_priority (is_active);

CREATE INDEX IF NOT EXISTS idx_references_request_priority_sort_order
    ON references_request_priority (sort_order);

CREATE INDEX IF NOT EXISTS idx_references_request_priority_level_value
    ON references_request_priority (level_value);

CREATE INDEX IF NOT EXISTS idx_references_request_status_is_active
    ON references_request_status (is_active);

CREATE INDEX IF NOT EXISTS idx_references_request_status_sort_order
    ON references_request_status (sort_order);

CREATE INDEX IF NOT EXISTS idx_references_request_status_is_final
    ON references_request_status (is_final);

DROP TRIGGER IF EXISTS trg_accounts_role_updated_at ON accounts_role;
CREATE TRIGGER trg_accounts_role_updated_at
BEFORE UPDATE ON accounts_role
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

DROP TRIGGER IF EXISTS trg_references_request_category_updated_at ON references_request_category;
CREATE TRIGGER trg_references_request_category_updated_at
BEFORE UPDATE ON references_request_category
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

DROP TRIGGER IF EXISTS trg_references_request_priority_updated_at ON references_request_priority;
CREATE TRIGGER trg_references_request_priority_updated_at
BEFORE UPDATE ON references_request_priority
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

DROP TRIGGER IF EXISTS trg_references_request_status_updated_at ON references_request_status;
CREATE TRIGGER trg_references_request_status_updated_at
BEFORE UPDATE ON references_request_status
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

COMMIT;