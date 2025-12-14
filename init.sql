-- Users table for authentication
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Invoices table to store core extracted data
CREATE TABLE invoices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    raw_file_url VARCHAR(1024) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'processing', -- e.g., processing, completed, failed
    vendor_name VARCHAR(255),
    invoice_date DATE,
    total_amount NUMERIC(10, 2),
    tax_amount NUMERIC(10, 2),
    currency VARCHAR(10),
    is_corrected BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Line items for each invoice
CREATE TABLE invoice_line_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_id UUID REFERENCES invoices(id) ON DELETE CASCADE,
    description TEXT,
    quantity NUMERIC(10, 2),
    unit_price NUMERIC(10, 2),
    total_price NUMERIC(10, 2)
);

-- Store user corrections for future retraining
CREATE TABLE invoice_corrections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_id UUID REFERENCES invoices(id),
    field_name VARCHAR(100), -- e.g., 'vendor_name', 'total_amount'
    original_value TEXT,
    corrected_value TEXT,
    corrected_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create indexes for performance
CREATE INDEX idx_invoices_user_id ON invoices(user_id);
CREATE INDEX idx_invoices_date ON invoices(invoice_date);
CREATE INDEX idx_line_items_invoice_id ON invoice_line_items(invoice_id);
