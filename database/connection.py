"""
Database connection and management for KERASEH Swap Bot
Supports both PostgreSQL and SQLite for development
"""

import os
import asyncio
import asyncpg
import aiosqlite
from typing import Optional, Dict, Any, List
from contextlib import asynccontextmanager
import logging

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Database manager supporting both PostgreSQL and SQLite"""
    
    def __init__(self, database_url: Optional[str] = None):
        self.database_url = database_url or os.getenv('DATABASE_URL')
        self.is_postgres = self.database_url and self.database_url.startswith('postgresql://')
        self.connection_pool: Optional[asyncpg.Pool] = None
        
    async def initialize(self):
        """Initialize database connection"""
        if self.is_postgres:
            await self._init_postgres()
        else:
            await self._init_sqlite()
    
    async def _init_postgres(self):
        """Initialize PostgreSQL connection pool"""
        try:
            self.connection_pool = await asyncpg.create_pool(
                self.database_url,
                min_size=5,
                max_size=20,
                command_timeout=60
            )
            logger.info("PostgreSQL connection pool initialized")
        except Exception as e:
            logger.error(f"Failed to initialize PostgreSQL: {e}")
            raise
    
    async def _init_sqlite(self):
        """Initialize SQLite connection"""
        try:
            # Create database directory if it doesn't exist
            os.makedirs('data', exist_ok=True)
            db_path = 'data/kera_swap.db'
            
            # Test connection
            async with aiosqlite.connect(db_path) as conn:
                await conn.execute("PRAGMA foreign_keys = ON")
                await conn.commit()
            
            logger.info(f"SQLite database initialized at {db_path}")
        except Exception as e:
            logger.error(f"Failed to initialize SQLite: {e}")
            raise
    
    @asynccontextmanager
    async def get_connection(self):
        """Get database connection"""
        if self.is_postgres:
            if not self.connection_pool:
                raise RuntimeError("Database not initialized")
            async with self.connection_pool.acquire() as conn:
                yield conn
        else:
            async with aiosqlite.connect('data/kera_swap.db') as conn:
                await conn.execute("PRAGMA foreign_keys = ON")
                yield conn
    
    async def execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """Execute a SELECT query and return results"""
        async with self.get_connection() as conn:
            if self.is_postgres:
                rows = await conn.fetch(query, *params)
                return [dict(row) for row in rows]
            else:
                cursor = await conn.execute(query, params)
                rows = await cursor.fetchall()
                columns = [description[0] for description in cursor.description]
                return [dict(zip(columns, row)) for row in rows]
    
    async def execute_command(self, command: str, params: tuple = ()) -> int:
        """Execute an INSERT/UPDATE/DELETE command and return affected rows"""
        async with self.get_connection() as conn:
            if self.is_postgres:
                result = await conn.execute(command, *params)
                return int(result.split()[-1])
            else:
                cursor = await conn.execute(command, params)
                await conn.commit()
                return cursor.rowcount
    
    async def execute_script(self, script: str):
        """Execute a SQL script"""
        async with self.get_connection() as conn:
            if self.is_postgres:
                await conn.execute(script)
            else:
                # Split script into individual statements for SQLite
                statements = [stmt.strip() for stmt in script.split(';') if stmt.strip()]
                for statement in statements:
                    if statement.upper().startswith(('CREATE', 'INSERT', 'UPDATE', 'DELETE', 'ALTER')):
                        await conn.execute(statement)
                await conn.commit()
    
    async def close(self):
        """Close database connections"""
        if self.connection_pool:
            await self.connection_pool.close()
            logger.info("Database connection pool closed")

# Global database manager instance
db_manager = DatabaseManager()

async def get_db():
    """Dependency to get database connection"""
    return db_manager

# User management functions
async def create_user(telegram_id: int, username: str = None, first_name: str = None, last_name: str = None) -> int:
    """Create a new user and return user ID"""
    query = """
    INSERT INTO users (telegram_id, username, first_name, last_name)
    VALUES ($1, $2, $3, $4)
    RETURNING id
    """
    result = await db_manager.execute_query(query, (telegram_id, username, first_name, last_name))
    return result[0]['id']

async def get_user_by_telegram_id(telegram_id: int) -> Optional[Dict[str, Any]]:
    """Get user by Telegram ID"""
    query = "SELECT * FROM users WHERE telegram_id = $1"
    result = await db_manager.execute_query(query, (telegram_id,))
    return result[0] if result else None

async def update_user_status(user_id: int, status: str) -> bool:
    """Update user status"""
    query = "UPDATE users SET status = $1, updated_at = CURRENT_TIMESTAMP WHERE id = $2"
    affected = await db_manager.execute_command(query, (status, user_id))
    return affected > 0

# Wallet management functions
async def add_user_wallet(user_id: int, wallet_address: str, wallet_type: str = 'ton') -> int:
    """Add a wallet for user"""
    query = """
    INSERT INTO user_wallets (user_id, wallet_address, wallet_type)
    VALUES ($1, $2, $3)
    RETURNING id
    """
    result = await db_manager.execute_query(query, (user_id, wallet_address, wallet_type))
    return result[0]['id']

async def get_user_wallets(user_id: int) -> List[Dict[str, Any]]:
    """Get all wallets for a user"""
    query = """
    SELECT * FROM user_wallets 
    WHERE user_id = $1 AND is_active = TRUE
    ORDER BY is_primary DESC, created_at DESC
    """
    return await db_manager.execute_query(query, (user_id,))

async def set_primary_wallet(user_id: int, wallet_id: int) -> bool:
    """Set a wallet as primary for user"""
    # First, unset all primary wallets for user
    await db_manager.execute_command(
        "UPDATE user_wallets SET is_primary = FALSE WHERE user_id = $1",
        (user_id,)
    )
    
    # Set the specified wallet as primary
    query = "UPDATE user_wallets SET is_primary = TRUE WHERE id = $1 AND user_id = $2"
    affected = await db_manager.execute_command(query, (wallet_id, user_id))
    return affected > 0

# Balance management functions
async def get_user_balance(user_id: int, currency: str) -> float:
    """Get user balance for a specific currency"""
    query = "SELECT balance FROM user_balances WHERE user_id = $1 AND currency_symbol = $2"
    result = await db_manager.execute_query(query, (user_id, currency))
    return float(result[0]['balance']) if result else 0.0

async def update_user_balance(user_id: int, currency: str, balance: float) -> bool:
    """Update user balance for a currency"""
    query = """
    INSERT INTO user_balances (user_id, currency_symbol, balance)
    VALUES ($1, $2, $3)
    ON CONFLICT (user_id, currency_symbol)
    DO UPDATE SET balance = $3, updated_at = CURRENT_TIMESTAMP
    """
    affected = await db_manager.execute_command(query, (user_id, currency, balance))
    return affected > 0

async def get_user_balances(user_id: int) -> Dict[str, float]:
    """Get all balances for a user"""
    query = """
    SELECT ub.currency_symbol, ub.balance
    FROM user_balances ub
    WHERE ub.user_id = $1
    """
    result = await db_manager.execute_query(query, (user_id,))
    return {row['currency_symbol']: float(row['balance']) for row in result}

# Transaction management functions
async def create_swap_transaction(
    user_id: int,
    from_currency: str,
    to_currency: str,
    from_amount: float,
    to_amount: float,
    exchange_rate: float,
    slippage_tolerance: float = 1.0
) -> str:
    """Create a new swap transaction and return transaction ID"""
    query = """
    INSERT INTO swap_transactions 
    (user_id, from_currency, to_currency, from_amount, to_amount, exchange_rate, slippage_tolerance)
    VALUES ($1, $2, $3, $4, $5, $6, $7)
    RETURNING id
    """
    result = await db_manager.execute_query(
        query, 
        (user_id, from_currency, to_currency, from_amount, to_amount, exchange_rate, slippage_tolerance)
    )
    return str(result[0]['id'])

async def update_transaction_status(transaction_id: str, status: str, ton_tx_hash: str = None) -> bool:
    """Update transaction status"""
    query = """
    UPDATE swap_transactions 
    SET status = $1, ton_tx_hash = $2, updated_at = CURRENT_TIMESTAMP
    WHERE id = $3
    """
    affected = await db_manager.execute_command(query, (status, ton_tx_hash, transaction_id))
    return affected > 0

async def get_user_transactions(user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
    """Get user's recent transactions"""
    query = """
    SELECT * FROM swap_transactions 
    WHERE user_id = $1 
    ORDER BY created_at DESC 
    LIMIT $2
    """
    return await db_manager.execute_query(query, (user_id, limit))

# Currency management functions
async def get_currencies() -> List[Dict[str, Any]]:
    """Get all active currencies"""
    query = "SELECT * FROM currencies WHERE is_active = TRUE ORDER BY symbol"
    return await db_manager.execute_query(query)

async def get_exchange_rate(from_currency: str, to_currency: str) -> Optional[float]:
    """Get current exchange rate between two currencies"""
    query = """
    SELECT rate FROM exchange_rates 
    WHERE from_currency = $1 AND to_currency = $2 AND is_active = TRUE
    ORDER BY created_at DESC 
    LIMIT 1
    """
    result = await db_manager.execute_query(query, (from_currency, to_currency))
    return float(result[0]['rate']) if result else None

async def add_exchange_rate(from_currency: str, to_currency: str, rate: float, source: str = 'api') -> bool:
    """Add a new exchange rate"""
    query = """
    INSERT INTO exchange_rates (from_currency, to_currency, rate, source)
    VALUES ($1, $2, $3, $4)
    """
    affected = await db_manager.execute_command(query, (from_currency, to_currency, rate, source))
    return affected > 0

# Bot commands functions
async def get_bot_commands() -> List[Dict[str, Any]]:
    """Get all active bot commands"""
    query = "SELECT * FROM bot_commands WHERE is_active = TRUE ORDER BY command"
    return await db_manager.execute_query(query)

async def get_command_response(command: str) -> Optional[str]:
    """Get response text for a command"""
    query = "SELECT response_text FROM bot_commands WHERE command = $1 AND is_active = TRUE"
    result = await db_manager.execute_query(query, (command,))
    return result[0]['response_text'] if result else None

# System settings functions
async def get_setting(key: str) -> Optional[str]:
    """Get a system setting value"""
    query = "SELECT value FROM system_settings WHERE key = $1"
    result = await db_manager.execute_query(query, (key,))
    return result[0]['value'] if result else None

async def set_setting(key: str, value: str, description: str = None) -> bool:
    """Set a system setting value"""
    query = """
    INSERT INTO system_settings (key, value, description)
    VALUES ($1, $2, $3)
    ON CONFLICT (key)
    DO UPDATE SET value = $2, updated_at = CURRENT_TIMESTAMP
    """
    affected = await db_manager.execute_command(query, (key, value, description))
    return affected > 0

# Admin functions
async def get_admin_users() -> List[Dict[str, Any]]:
    """Get all admin users"""
    query = "SELECT * FROM users WHERE is_admin = TRUE ORDER BY created_at"
    return await db_manager.execute_query(query)

async def make_user_admin(user_id: int) -> bool:
    """Make a user admin"""
    query = "UPDATE users SET is_admin = TRUE, updated_at = CURRENT_TIMESTAMP WHERE id = $1"
    affected = await db_manager.execute_command(query, (user_id,))
    return affected > 0

async def log_admin_action(admin_user_id: int, action_type: str, target_type: str = None, target_id: str = None, description: str = None) -> bool:
    """Log an admin action"""
    query = """
    INSERT INTO admin_actions (admin_user_id, action_type, target_type, target_id, description)
    VALUES ($1, $2, $3, $4, $5)
    """
    affected = await db_manager.execute_command(query, (admin_user_id, action_type, target_type, target_id, description))
    return affected > 0

# Statistics functions
async def get_user_stats() -> Dict[str, Any]:
    """Get user statistics"""
    query = """
    SELECT 
        COUNT(*) as total_users,
        COUNT(CASE WHEN status = 'active' THEN 1 END) as active_users,
        COUNT(CASE WHEN status = 'suspended' THEN 1 END) as suspended_users,
        COUNT(CASE WHEN is_admin = TRUE THEN 1 END) as admin_users
    FROM users
    """
    result = await db_manager.execute_query(query)
    return result[0] if result else {}

async def get_transaction_stats() -> Dict[str, Any]:
    """Get transaction statistics"""
    query = """
    SELECT 
        COUNT(*) as total_transactions,
        COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed_transactions,
        COUNT(CASE WHEN status = 'failed' THEN 1 END) as failed_transactions,
        SUM(CASE WHEN status = 'completed' THEN from_amount ELSE 0 END) as total_volume
    FROM swap_transactions
    """
    result = await db_manager.execute_query(query)
    return result[0] if result else {}

# Initialize database
async def init_database():
    """Initialize database with schema"""
    await db_manager.initialize()
    
    # If using SQLite, create tables from schema
    if not db_manager.is_postgres:
        schema_file = 'database_schema.sql'
        if os.path.exists(schema_file):
            with open(schema_file, 'r', encoding='utf-8') as f:
                schema = f.read()
            await db_manager.execute_script(schema)
            logger.info("SQLite database schema loaded")

# Cleanup function
async def cleanup_database():
    """Clean up database connections"""
    await db_manager.close()