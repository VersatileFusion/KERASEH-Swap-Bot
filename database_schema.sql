-- =====================================================
-- KERASEH Swap Bot - Complete Database Schema
-- =====================================================
-- This schema supports both Telegram Bot and Web Admin Panel
-- Created for TON Network cryptocurrency exchange platform

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- =====================================================
-- 1. CORE USER MANAGEMENT TABLES
-- =====================================================

-- Users table - Main user information
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    telegram_id BIGINT UNIQUE,
    username VARCHAR(255),
    first_name VARCHAR(255),
    last_name VARCHAR(255),
    language_code VARCHAR(10) DEFAULT 'en',
    status VARCHAR(50) NOT NULL DEFAULT 'active', -- active, suspended, banned, new
    is_admin BOOLEAN NOT NULL DEFAULT FALSE,
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    join_date TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_activity TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT valid_status CHECK (status IN ('active', 'suspended', 'banned', 'new')),
    CONSTRAINT telegram_id_required CHECK (telegram_id IS NOT NULL)
);

-- User wallets - TON wallet addresses
CREATE TABLE user_wallets (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    wallet_address VARCHAR(255) UNIQUE NOT NULL,
    wallet_type VARCHAR(50) NOT NULL DEFAULT 'ton', -- ton, tonkeeper, etc.
    is_primary BOOLEAN NOT NULL DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    connected_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_used TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT valid_wallet_type CHECK (wallet_type IN ('ton', 'tonkeeper', 'mytonwallet', 'other')),
    CONSTRAINT unique_primary_wallet_per_user UNIQUE (user_id, is_primary) DEFERRABLE INITIALLY DEFERRED
);

-- =====================================================
-- 2. CURRENCY AND BALANCE MANAGEMENT
-- =====================================================

-- Supported currencies
CREATE TABLE currencies (
    symbol VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    jetton_address VARCHAR(255),
    decimals INTEGER NOT NULL DEFAULT 9,
    is_native BOOLEAN NOT NULL DEFAULT FALSE, -- TRUE for TON
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    min_swap_amount DECIMAL(20, 8) DEFAULT 0.001,
    max_swap_amount DECIMAL(20, 8) DEFAULT 1000000,
    icon_url VARCHAR(500),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT valid_decimals CHECK (decimals >= 0 AND decimals <= 18),
    CONSTRAINT valid_amounts CHECK (min_swap_amount >= 0 AND max_swap_amount > min_swap_amount)
);

-- User balances for different currencies
CREATE TABLE user_balances (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    currency_symbol VARCHAR(10) NOT NULL REFERENCES currencies(symbol) ON DELETE CASCADE,
    balance DECIMAL(20, 8) NOT NULL DEFAULT 0.0,
    locked_balance DECIMAL(20, 8) NOT NULL DEFAULT 0.0, -- For pending transactions
    last_updated TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT unique_user_currency UNIQUE (user_id, currency_symbol),
    CONSTRAINT valid_balances CHECK (balance >= 0 AND locked_balance >= 0)
);

-- =====================================================
-- 3. TRANSACTION MANAGEMENT
-- =====================================================

-- Swap transactions
CREATE TABLE swap_transactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    from_currency VARCHAR(10) NOT NULL REFERENCES currencies(symbol),
    to_currency VARCHAR(10) NOT NULL REFERENCES currencies(symbol),
    from_amount DECIMAL(20, 8) NOT NULL,
    to_amount DECIMAL(20, 8) NOT NULL,
    exchange_rate DECIMAL(20, 8) NOT NULL,
    slippage_tolerance DECIMAL(5, 2) DEFAULT 1.0, -- Percentage
    status VARCHAR(50) NOT NULL DEFAULT 'pending', -- pending, processing, completed, failed, cancelled
    ton_tx_hash VARCHAR(255),
    ton_tx_lt BIGINT,
    ton_tx_fee DECIMAL(20, 8),
    error_message TEXT,
    expires_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT valid_status CHECK (status IN ('pending', 'processing', 'completed', 'failed', 'cancelled')),
    CONSTRAINT valid_amounts CHECK (from_amount > 0 AND to_amount > 0),
    CONSTRAINT valid_slippage CHECK (slippage_tolerance >= 0 AND slippage_tolerance <= 100)
);

-- Transaction logs for audit trail
CREATE TABLE transaction_logs (
    id SERIAL PRIMARY KEY,
    transaction_id UUID NOT NULL REFERENCES swap_transactions(id) ON DELETE CASCADE,
    log_level VARCHAR(20) NOT NULL, -- info, warning, error, debug
    message TEXT NOT NULL,
    data JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT valid_log_level CHECK (log_level IN ('info', 'warning', 'error', 'debug'))
);

-- =====================================================
-- 4. PRICING AND RATE MANAGEMENT
-- =====================================================

-- Exchange rates history
CREATE TABLE exchange_rates (
    id SERIAL PRIMARY KEY,
    from_currency VARCHAR(10) NOT NULL REFERENCES currencies(symbol),
    to_currency VARCHAR(10) NOT NULL REFERENCES currencies(symbol),
    rate DECIMAL(20, 8) NOT NULL,
    source VARCHAR(50) NOT NULL, -- smart_contract, api, manual
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    valid_until TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT valid_rate CHECK (rate > 0),
    CONSTRAINT valid_source CHECK (source IN ('smart_contract', 'api', 'manual'))
);

-- Price impact calculations
CREATE TABLE price_impacts (
    id SERIAL PRIMARY KEY,
    from_currency VARCHAR(10) NOT NULL REFERENCES currencies(symbol),
    to_currency VARCHAR(10) NOT NULL REFERENCES currencies(symbol),
    amount DECIMAL(20, 8) NOT NULL,
    price_impact_percentage DECIMAL(5, 4) NOT NULL, -- e.g., 0.1234 for 0.1234%
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT valid_amount CHECK (amount > 0),
    CONSTRAINT valid_price_impact CHECK (price_impact_percentage >= 0)
);

-- =====================================================
-- 5. BOT COMMANDS AND CONTENT MANAGEMENT
-- =====================================================

-- Bot commands
CREATE TABLE bot_commands (
    id SERIAL PRIMARY KEY,
    command VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    response_text TEXT,
    is_admin_only BOOLEAN NOT NULL DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    usage_count INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- App content (help text, terms, etc.)
CREATE TABLE app_content (
    key VARCHAR(50) PRIMARY KEY,
    value TEXT,
    language VARCHAR(10) DEFAULT 'en',
    is_html BOOLEAN NOT NULL DEFAULT FALSE,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by INTEGER REFERENCES users(id)
);

-- User sessions for web app
CREATE TABLE user_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    session_token VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_used TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- 6. ADMIN AND SYSTEM MANAGEMENT
-- =====================================================

-- System settings
CREATE TABLE system_settings (
    key VARCHAR(100) PRIMARY KEY,
    value TEXT,
    description TEXT,
    data_type VARCHAR(20) NOT NULL DEFAULT 'string', -- string, number, boolean, json
    is_encrypted BOOLEAN NOT NULL DEFAULT FALSE,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by INTEGER REFERENCES users(id),
    
    -- Constraints
    CONSTRAINT valid_data_type CHECK (data_type IN ('string', 'number', 'boolean', 'json'))
);

-- Admin actions log
CREATE TABLE admin_actions (
    id SERIAL PRIMARY KEY,
    admin_user_id INTEGER NOT NULL REFERENCES users(id),
    action_type VARCHAR(50) NOT NULL,
    target_type VARCHAR(50), -- user, currency, command, etc.
    target_id VARCHAR(100),
    description TEXT,
    data JSONB,
    ip_address INET,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT valid_action_type CHECK (action_type IN ('create', 'update', 'delete', 'suspend', 'activate', 'ban', 'unban'))
);

-- System notifications
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE, -- NULL for system-wide notifications
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    type VARCHAR(50) NOT NULL DEFAULT 'info', -- info, warning, error, success
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    expires_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT valid_type CHECK (type IN ('info', 'warning', 'error', 'success'))
);

-- =====================================================
-- 7. SECURITY AND AUDIT
-- =====================================================

-- Failed login attempts
CREATE TABLE failed_login_attempts (
    id SERIAL PRIMARY KEY,
    telegram_id BIGINT,
    ip_address INET,
    user_agent TEXT,
    attempt_count INTEGER NOT NULL DEFAULT 1,
    last_attempt TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_blocked BOOLEAN NOT NULL DEFAULT FALSE,
    blocked_until TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- API rate limiting
CREATE TABLE api_rate_limits (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    ip_address INET,
    endpoint VARCHAR(255) NOT NULL,
    request_count INTEGER NOT NULL DEFAULT 1,
    window_start TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_blocked BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- 8. INDEXES FOR PERFORMANCE
-- =====================================================

-- User indexes
CREATE INDEX idx_users_telegram_id ON users(telegram_id);
CREATE INDEX idx_users_status ON users(status);
CREATE INDEX idx_users_join_date ON users(join_date);
CREATE INDEX idx_users_last_activity ON users(last_activity);

-- Wallet indexes
CREATE INDEX idx_user_wallets_user_id ON user_wallets(user_id);
CREATE INDEX idx_user_wallets_address ON user_wallets(wallet_address);
CREATE INDEX idx_user_wallets_active ON user_wallets(is_active);

-- Balance indexes
CREATE INDEX idx_user_balances_user_id ON user_balances(user_id);
CREATE INDEX idx_user_balances_currency ON user_balances(currency_symbol);
CREATE INDEX idx_user_balances_updated ON user_balances(last_updated);

-- Transaction indexes
CREATE INDEX idx_swap_transactions_user_id ON swap_transactions(user_id);
CREATE INDEX idx_swap_transactions_status ON swap_transactions(status);
CREATE INDEX idx_swap_transactions_created ON swap_transactions(created_at);
CREATE INDEX idx_swap_transactions_ton_hash ON swap_transactions(ton_tx_hash);

-- Rate indexes
CREATE INDEX idx_exchange_rates_currencies ON exchange_rates(from_currency, to_currency);
CREATE INDEX idx_exchange_rates_active ON exchange_rates(is_active);
CREATE INDEX idx_exchange_rates_created ON exchange_rates(created_at);

-- Session indexes
CREATE INDEX idx_user_sessions_user_id ON user_sessions(user_id);
CREATE INDEX idx_user_sessions_token ON user_sessions(session_token);
CREATE INDEX idx_user_sessions_expires ON user_sessions(expires_at);

-- Security indexes
CREATE INDEX idx_failed_logins_telegram ON failed_login_attempts(telegram_id);
CREATE INDEX idx_failed_logins_ip ON failed_login_attempts(ip_address);
CREATE INDEX idx_rate_limits_user ON api_rate_limits(user_id);
CREATE INDEX idx_rate_limits_ip ON api_rate_limits(ip_address);

-- =====================================================
-- 9. INITIAL DATA INSERTION
-- =====================================================

-- Insert default currencies
INSERT INTO currencies (symbol, name, jetton_address, decimals, is_native, min_swap_amount, max_swap_amount) VALUES
('TON', 'Toncoin', NULL, 9, TRUE, 0.01, 100000),
('USDT', 'Tether', 'EQB_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A', 6, FALSE, 1.0, 1000000),
('KRA', 'Kraken Token', 'YOUR_KRA_JETTON_ADDRESS_HERE', 9, FALSE, 0.1, 1000000);

-- Insert default bot commands
INSERT INTO bot_commands (command, description, response_text, is_admin_only) VALUES
('/start', 'Welcome message and bot introduction', '🎉 Welcome to KERASEH Swap Bot!\n\nThis bot allows you to securely swap cryptocurrencies on the TON network.\n\nUse /help to see available commands.', FALSE),
('/help', 'Guide on how to use the bot', '📖 **How to use KERASEH Swap Bot:**\n\n1. Connect your TON wallet using /wallet\n2. Check your balance with /balance\n3. Start swapping with /swap\n4. View transaction history with /history\n\nFor support, contact our team!', FALSE),
('/swap', 'Start the currency swap process', '💱 **Currency Swap**\n\nSelect the currencies you want to swap and enter the amount. The bot will show you the current exchange rate and estimated output.', FALSE),
('/wallet', 'Manage your wallet connection', '🔗 **Wallet Management**\n\nConnect your TON wallet to start using the swap service. Your wallet address will be securely stored and used for transactions.', FALSE),
('/balance', 'Check your current balances', '💰 **Your Balances**\n\nView your current cryptocurrency balances across all supported currencies.', FALSE),
('/history', 'View transaction history', '📊 **Transaction History**\n\nSee all your past swap transactions with detailed information.', FALSE);

-- Insert default app content
INSERT INTO app_content (key, value, language) VALUES
('help_text', 'Welcome to KERASEH Swap! To start, connect your TON wallet. Select the currency you want to send and the one you want to receive. Enter the amount and check the estimated rate. Press ''Continue'' to securely complete your transaction. For any issues, contact our support team via the link in the footer.', 'en'),
('terms_text', 'These are the Terms of Service. By using this application, you agree to these terms. Please read them carefully. We reserve the right to modify these terms at any time. Your continued use of the service constitutes your acceptance of such changes. You must be of legal age to use this service.', 'en'),
('privacy_text', 'Privacy Policy: We collect minimal data necessary for providing our service. Your wallet addresses and transaction data are stored securely. We do not share your personal information with third parties without your consent.', 'en');

-- Insert default system settings
INSERT INTO system_settings (key, value, description, data_type, is_encrypted) VALUES
('telegram_bot_token', 'YOUR_TELEGRAM_BOT_TOKEN', 'The API token for the Telegram Bot', 'string', TRUE),
('exchange_api_key', 'YOUR_EXCHANGE_API_KEY', 'The API key for external exchange services', 'string', TRUE),
('admin_wallet_address', 'EQC_ADMIN_WALLET_ADDRESS', 'The primary admin wallet address', 'string', FALSE),
('min_swap_amount_ton', '0.01', 'Minimum TON amount for swaps', 'number', FALSE),
('max_swap_amount_ton', '100000', 'Maximum TON amount for swaps', 'number', FALSE),
('default_slippage', '1.0', 'Default slippage tolerance percentage', 'number', FALSE),
('swap_fee_percentage', '0.5', 'Swap fee percentage', 'number', FALSE),
('maintenance_mode', 'false', 'Enable maintenance mode', 'boolean', FALSE),
('rate_update_interval', '30', 'Rate update interval in seconds', 'number', FALSE);

-- =====================================================
-- 10. FUNCTIONS AND TRIGGERS
-- =====================================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply updated_at triggers to relevant tables
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_currencies_updated_at BEFORE UPDATE ON currencies FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_user_balances_updated_at BEFORE UPDATE ON user_balances FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_swap_transactions_updated_at BEFORE UPDATE ON swap_transactions FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_bot_commands_updated_at BEFORE UPDATE ON bot_commands FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_app_content_updated_at BEFORE UPDATE ON app_content FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_system_settings_updated_at BEFORE UPDATE ON system_settings FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Function to clean up expired sessions
CREATE OR REPLACE FUNCTION cleanup_expired_sessions()
RETURNS void AS $$
BEGIN
    DELETE FROM user_sessions WHERE expires_at < CURRENT_TIMESTAMP;
    DELETE FROM failed_login_attempts WHERE last_attempt < CURRENT_TIMESTAMP - INTERVAL '24 hours' AND is_blocked = FALSE;
    DELETE FROM api_rate_limits WHERE window_start < CURRENT_TIMESTAMP - INTERVAL '1 hour';
END;
$$ language 'plpgsql';

-- Function to get user balance
CREATE OR REPLACE FUNCTION get_user_balance(p_user_id INTEGER, p_currency VARCHAR(10))
RETURNS DECIMAL(20, 8) AS $$
DECLARE
    balance DECIMAL(20, 8);
BEGIN
    SELECT COALESCE(ub.balance, 0) INTO balance
    FROM user_balances ub
    WHERE ub.user_id = p_user_id AND ub.currency_symbol = p_currency;
    
    RETURN COALESCE(balance, 0);
END;
$$ language 'plpgsql';

-- Function to check if user can perform swap
CREATE OR REPLACE FUNCTION can_user_swap(p_user_id INTEGER, p_currency VARCHAR(10), p_amount DECIMAL(20, 8))
RETURNS BOOLEAN AS $$
DECLARE
    user_status VARCHAR(50);
    user_balance DECIMAL(20, 8);
    min_amount DECIMAL(20, 8);
    max_amount DECIMAL(20, 8);
BEGIN
    -- Check user status
    SELECT status INTO user_status FROM users WHERE id = p_user_id;
    IF user_status != 'active' THEN
        RETURN FALSE;
    END IF;
    
    -- Check balance
    user_balance := get_user_balance(p_user_id, p_currency);
    IF user_balance < p_amount THEN
        RETURN FALSE;
    END IF;
    
    -- Check amount limits
    SELECT min_swap_amount, max_swap_amount INTO min_amount, max_amount
    FROM currencies WHERE symbol = p_currency AND is_active = TRUE;
    
    IF p_amount < min_amount OR p_amount > max_amount THEN
        RETURN FALSE;
    END IF;
    
    RETURN TRUE;
END;
$$ language 'plpgsql';

-- =====================================================
-- 11. VIEWS FOR COMMON QUERIES
-- =====================================================

-- User summary view
CREATE VIEW user_summary AS
SELECT 
    u.id,
    u.telegram_id,
    u.username,
    u.first_name,
    u.last_name,
    u.status,
    u.is_admin,
    u.join_date,
    u.last_activity,
    COUNT(uw.id) as wallet_count,
    COUNT(st.id) as transaction_count
FROM users u
LEFT JOIN user_wallets uw ON u.id = uw.user_id AND uw.is_active = TRUE
LEFT JOIN swap_transactions st ON u.id = st.user_id
GROUP BY u.id, u.telegram_id, u.username, u.first_name, u.last_name, u.status, u.is_admin, u.join_date, u.last_activity;

-- Active rates view
CREATE VIEW active_exchange_rates AS
SELECT 
    from_currency,
    to_currency,
    rate,
    source,
    created_at
FROM exchange_rates
WHERE is_active = TRUE
AND (valid_until IS NULL OR valid_until > CURRENT_TIMESTAMP)
ORDER BY created_at DESC;

-- Transaction summary view
CREATE VIEW transaction_summary AS
SELECT 
    st.id,
    st.user_id,
    u.username,
    st.from_currency,
    st.to_currency,
    st.from_amount,
    st.to_amount,
    st.exchange_rate,
    st.status,
    st.created_at,
    st.completed_at
FROM swap_transactions st
JOIN users u ON st.user_id = u.id
ORDER BY st.created_at DESC;

-- =====================================================
-- 12. COMMENTS AND DOCUMENTATION
-- =====================================================

COMMENT ON TABLE users IS 'Main user table storing Telegram user information';
COMMENT ON TABLE user_wallets IS 'TON wallet addresses connected by users';
COMMENT ON TABLE currencies IS 'Supported cryptocurrencies for swapping';
COMMENT ON TABLE user_balances IS 'User balances for different currencies';
COMMENT ON TABLE swap_transactions IS 'All swap transactions performed by users';
COMMENT ON TABLE exchange_rates IS 'Historical exchange rates from various sources';
COMMENT ON TABLE bot_commands IS 'Telegram bot commands and their responses';
COMMENT ON TABLE system_settings IS 'System configuration settings';
COMMENT ON TABLE admin_actions IS 'Audit log of admin actions';

-- =====================================================
-- END OF SCHEMA
-- =====================================================