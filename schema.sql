-- SQL schema for the KERASEH Swap application
-- This script can be used to initialize the database tables.

-- Table to store user information and their balances
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    wallet_address VARCHAR(255) UNIQUE NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'New', -- e.g., 'Active', 'Suspended', 'New'
    join_date TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Table to store user balances for different currencies
-- This allows for adding new currencies without altering the users table structure.
CREATE TABLE balances (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    currency_symbol VARCHAR(10) NOT NULL,
    amount NUMERIC(20, 8) NOT NULL DEFAULT 0.0,
    UNIQUE(user_id, currency_symbol) -- Each user can only have one balance per currency
);

-- Table for swappable currencies and their details
CREATE TABLE currencies (
    symbol VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    jetton_address VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Table for Telegram bot commands
CREATE TABLE bot_commands (
    id SERIAL PRIMARY KEY,
    command VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    is_admin_only BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Table for editable text content (like Help and Terms)
CREATE TABLE app_content (
    key VARCHAR(50) PRIMARY KEY,
    value TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Table for application settings like API keys and admin wallet
CREATE TABLE settings (
    key VARCHAR(100) PRIMARY KEY,
    value TEXT,
    description TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Insert default values that are currently hardcoded in the app
-- This makes them manageable from the database.

INSERT INTO currencies (symbol, name, jetton_address) VALUES
('TON', 'Toncoin', 'N/A'),
('USDT', 'Tether', 'EQB_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A'),
('KRA', 'Kraken Token', 'YOUR_KRA_JETTON_ADDRESS_HERE');

INSERT INTO bot_commands (command, description, is_admin_only) VALUES
('/start', 'Welcome message and bot introduction.', FALSE),
('/help', 'Guide on how to use the bot.', FALSE),
('/swap', 'Start the currency swap process.', FALSE);

INSERT INTO app_content (key, value) VALUES
('help_text', 'Welcome to KERASEH Swap! To start, connect your TON wallet. Select the currency you want to send and the one you want to receive. Enter the amount and check the estimated rate. Press ''Continue'' to securely complete your transaction. For any issues, contact our support team via the link in the footer.'),
('terms_text', 'These are the Terms of Service. By using this application, you agree to these terms. Please read them carefully. We reserve the right to modify these terms at any time. Your continued use of the service constitutes your acceptance of such changes. You must be of legal age to use this service.');

INSERT INTO settings (key, value, description) VALUES
('telegram_api_key', '123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11', 'The API token for the Telegram Bot.'),
('exchange_api_key', 'YOUR_EXCHANGE_API_KEY_GOES_HERE', 'The API key for the external exchange service, if any.'),
('admin_wallet_address', 'EQC_ADMIN_WALLET_ADDRESS_...', 'The primary wallet address for administrative purposes.');

-- You can add indexes for performance optimization
CREATE INDEX idx_users_wallet_address ON users(wallet_address);
CREATE INDEX idx_balances_user_id ON balances(user_id);
CREATE INDEX idx_balances_currency_symbol ON balances(currency_symbol);
