BEGIN;

CREATE TABLE IF NOT EXISTS accounts_profile (
    id BIGSERIAL PRIMARY KEY,

    user_id BIGINT NOT NULL UNIQUE,
    role_id BIGINT NOT NULL,

    middle_name VARCHAR(150),
    phone VARCHAR(32),
    department VARCHAR(255),
    position VARCHAR(255),

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_accounts_profile_role
        FOREIGN KEY (role_id)
        REFERENCES accounts_role (id)
        ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_accounts_profile_user_id
    ON accounts_profile (user_id);

CREATE INDEX IF NOT EXISTS idx_accounts_profile_role_id
    ON accounts_profile (role_id);

CREATE INDEX IF NOT EXISTS idx_accounts_profile_is_active
    ON accounts_profile (is_active);

CREATE INDEX IF NOT EXISTS idx_accounts_profile_department
    ON accounts_profile (department);

DROP TRIGGER IF EXISTS trg_accounts_profile_updated_at ON accounts_profile;
CREATE TRIGGER trg_accounts_profile_updated_at
BEFORE UPDATE ON accounts_profile
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

COMMIT;