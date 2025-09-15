#!/usr/bin/env python3
"""
Test script for TON network connection and wallet balance checking
"""

import asyncio
import logging
import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.ton_service import test_ton_connection, get_balance, get_wallet_info, validate_wallet_address

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

async def test_wallet_balance(wallet_address: str):
    """Test wallet balance retrieval"""
    try:
        logger.info(f"Testing wallet balance for: {wallet_address}")
        
        # Validate address
        is_valid = await validate_wallet_address(wallet_address)
        if not is_valid:
            logger.error("Invalid wallet address format")
            return False
        
        # Get balance
        balance = await get_balance(wallet_address)
        logger.info(f"TON Balance: {balance}")
        
        # Get full wallet info
        wallet_info = await get_wallet_info(wallet_address)
        logger.info(f"Wallet Info: {wallet_info}")
        
        return True
        
    except Exception as e:
        logger.error(f"Error testing wallet balance: {e}")
        return False

async def main():
    """Main test function"""
    logger.info("Starting TON connection test...")
    
    # Test 1: Basic connection
    logger.info("Test 1: Testing TON network connection...")
    connection_ok = await test_ton_connection()
    if connection_ok:
        logger.info("✅ TON network connection successful")
    else:
        logger.error("❌ TON network connection failed")
        return
    
    # Test 2: Wallet balance (you can change this to your wallet address)
    test_wallet = "EQC_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A"
    logger.info(f"Test wallet address: {test_wallet}")
    logger.info(f"Address length: {len(test_wallet)}")
    logger.info(f"Address starts with: {test_wallet[:3]}")
    logger.info(f"Test 2: Testing wallet balance for {test_wallet}")
    
    balance_ok = await test_wallet_balance(test_wallet)
    if balance_ok:
        logger.info("✅ Wallet balance test successful")
    else:
        logger.error("❌ Wallet balance test failed")
    
    logger.info("Test completed!")

if __name__ == "__main__":
    asyncio.run(main())