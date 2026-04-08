BEGIN;

CREATE TABLE IF NOT EXISTS contractors_contractor (
    id BIGSERIAL PRIMARY KEY,
    company_name VARCHAR(255) NOT NULL,
    contractor_code VARCHAR(50) NOT NULL UNIQUE,
    tax_number VARCHAR(20) UNIQUE,
    address TEXT,
    phone VARCHAR(32),
    email VARCHAR(254),
    contact_person VARCHAR(255),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT chk_contractors_contractor_code
        CHECK (contractor_code ~ '^[A-Z0-9_-]+$'),

    CONSTRAINT chk_contractors_contractor_email
        CHECK (
            email IS NULL
            OR POSITION('@' IN email) > 1
        )
);

CREATE INDEX IF NOT EXISTS idx_contractors_contractor_company_name
    ON contractors_contractor (company_name);

CREATE INDEX IF NOT EXISTS idx_contractors_contractor_tax_number
    ON contractors_contractor (tax_number);

CREATE INDEX IF NOT EXISTS idx_contractors_contractor_is_active
    ON contractors_contractor (is_active);

CREATE INDEX IF NOT EXISTS idx_contractors_contractor_contact_person
    ON contractors_contractor (contact_person);

DROP TRIGGER IF EXISTS trg_contractors_contractor_updated_at ON contractors_contractor;
CREATE TRIGGER trg_contractors_contractor_updated_at
BEFORE UPDATE ON contractors_contractor
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

COMMIT;