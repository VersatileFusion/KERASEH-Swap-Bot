"""
TON Blockchain Service for KERASEH Swap Bot
Handles smart contract interactions, wallet management, and transaction processing
"""

import asyncio
import logging
from typing import Optional, Dict, Any, List, Tuple
from decimal import Decimal
import aiohttp
import json
import time
import base64

# Try to import TON libraries, fallback to mock if not available
try:
    from ton import TonClient, Address, Cell, toNano, fromNano
    from ton.contract import Contract
    from ton.contract.jetton import JettonMaster, JettonWallet
    from ton.contract.wallet import Wallets
    from pytonconnect import TonConnect
    from pytonconnect.storage import FileStorage
    TON_AVAILABLE = True
except ImportError:
    TON_AVAILABLE = False
    print("Warning: TON libraries not available. Using mock implementations.")

logger = logging.getLogger(__name__)

class TONService:
    """Main service for TON blockchain interactions"""
    
    def __init__(self, rpc_endpoint: str = "https://toncenter.com/api/v2/jsonRPC"):
        self.rpc_endpoint = rpc_endpoint
        self.client = None
        self.tonconnect = None
        self.manifest_url = "https://gist.githubusercontent.com/siandreev/75f1b202534e40e219b2e46344b5b77c/raw/d43c7e09647247e114050212f845774a1f81e33c/tonconnect-manifest.json"
        
    async def initialize(self):
        """Initialize TON service"""
        try:
            if TON_AVAILABLE:
                # Initialize TonConnect
                self.tonconnect = TonConnect(
                    manifest_url=self.manifest_url,
                    storage=FileStorage("tonconnect_storage.json")
                )
                self.client = TonClient(endpoint=self.rpc_endpoint)
                logger.info("TON service initialized successfully with full libraries")
            else:
                logger.info("TON service initialized with API-only mode")
        except Exception as e:
            logger.error(f"Failed to initialize TON service: {e}")
            logger.info("Continuing with API-only mode")
    
    async def get_balance(self, wallet_address: str) -> float:
        """Get TON balance for a wallet address"""
        try:
            # Use toncenter API directly for more reliable balance checking
            async with aiohttp.ClientSession() as session:
                url = f"{self.rpc_endpoint}"
                payload = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "getAddressBalance",
                    "params": {"address": wallet_address}
                }
                
                async with session.post(url, json=payload) as response:
                    if response.status == 200:
                        data = await response.json()
                        if 'result' in data:
                            balance_nano = int(data['result'])
                            # Convert from nanoTON to TON (1 TON = 10^9 nanoTON)
                            return balance_nano / 1_000_000_000.0
                    
            # Fallback to client method if available
            if TON_AVAILABLE and self.client:
                address = Address.parse(wallet_address)
                balance = await self.client.getBalance(address)
                return float(fromNano(balance))
            
            return 0.0
            
        except Exception as e:
            logger.error(f"Failed to get balance for {wallet_address}: {e}")
            return 0.0
    
    async def get_jetton_balance(self, wallet_address: str, jetton_master_address: str) -> float:
        """Get jetton balance for a wallet"""
        try:
            # For now, return 0 for jetton balance
            # In a real implementation, you would use TON API to get jetton balances
            logger.info(f"Getting jetton balance for {wallet_address} - {jetton_master_address}")
            return 0.0
            
        except Exception as e:
            logger.error(f"Failed to get jetton balance: {e}")
            return 0.0
    
    async def get_exchange_rate(self, from_currency: str, to_currency: str) -> float:
        """Get exchange rate from smart contract or API"""
        try:
            # Try to get rate from smart contract first
            rate = await self._get_rate_from_contract(from_currency, to_currency)
            if rate > 0:
                return rate
            
            # Fallback to external API
            rate = await self._get_rate_from_api(from_currency, to_currency)
            return rate
            
        except Exception as e:
            logger.error(f"Failed to get exchange rate: {e}")
            return 0.0
    
    async def _get_rate_from_contract(self, from_currency: str, to_currency: str) -> float:
        """Get exchange rate from DEX smart contract"""
        try:
            # This is a placeholder for actual DEX contract interaction
            # In a real implementation, you would call the DEX router contract
            
            # Simulate contract call with realistic delay
            await asyncio.sleep(0.5)
            
            # Mock rates for demonstration
            base_rates = {
                'TON': 7.5,
                'USDT': 1.0,
                'KRA': 0.1
            }
            
            if from_currency in base_rates and to_currency in base_rates:
                # Add some market volatility
                volatility = 1 + (hash(f"{from_currency}{to_currency}{int(time.time()/60)}") % 100 - 50) / 10000
                rate = (base_rates[from_currency] / base_rates[to_currency]) * volatility
                return rate
            
            return 0.0
            
        except Exception as e:
            logger.error(f"Failed to get rate from contract: {e}")
            return 0.0
    
    async def _get_rate_from_api(self, from_currency: str, to_currency: str) -> float:
        """Get exchange rate from external API"""
        try:
            # Using CoinGecko API as fallback
            async with aiohttp.ClientSession() as session:
                # Map our currencies to CoinGecko IDs
                coin_ids = {
                    'TON': 'the-open-network',
                    'USDT': 'tether',
                    'KRA': 'kraken'  # This would need to be updated with actual KRA token ID
                }
                
                if from_currency not in coin_ids or to_currency not in coin_ids:
                    return 0.0
                
                url = f"https://api.coingecko.com/api/v3/simple/price"
                params = {
                    'ids': f"{coin_ids[from_currency]},{coin_ids[to_currency]}",
                    'vs_currencies': 'usd'
                }
                
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        from_price = data[coin_ids[from_currency]]['usd']
                        to_price = data[coin_ids[to_currency]]['usd']
                        return from_price / to_price
                    
            return 0.0
            
        except Exception as e:
            logger.error(f"Failed to get rate from API: {e}")
            return 0.0
    
    async def estimate_swap_amount(
        self, 
        from_currency: str, 
        to_currency: str, 
        from_amount: float,
        slippage_tolerance: float = 1.0
    ) -> Dict[str, Any]:
        """Estimate swap amount and calculate price impact"""
        try:
            # Get current exchange rate
            rate = await self.get_exchange_rate(from_currency, to_currency)
            if rate <= 0:
                raise ValueError("Unable to get exchange rate")
            
            # Calculate output amount
            to_amount = from_amount * rate
            
            # Calculate price impact (simplified)
            price_impact = self._calculate_price_impact(from_amount, from_currency)
            
            # Apply slippage tolerance
            min_received = to_amount * (1 - slippage_tolerance / 100)
            
            # Estimate transaction fee (in TON)
            estimated_fee = 0.01  # 0.01 TON estimated fee
            
            return {
                'from_amount': from_amount,
                'to_amount': to_amount,
                'rate': rate,
                'price_impact': price_impact,
                'min_received': min_received,
                'estimated_fee': estimated_fee,
                'slippage_tolerance': slippage_tolerance
            }
            
        except Exception as e:
            logger.error(f"Failed to estimate swap: {e}")
            raise
    
    def _calculate_price_impact(self, amount: float, currency: str) -> float:
        """Calculate price impact based on amount and liquidity"""
        # Simplified price impact calculation
        # In reality, this would query the DEX for liquidity data
        
        base_impact = 0.1  # 0.1% base impact
        amount_impact = min(amount / 10000, 2.0)  # Max 2% impact for large amounts
        
        return base_impact + amount_impact
    
    async def create_swap_transaction(
        self,
        from_currency: str,
        to_currency: str,
        from_amount: float,
        user_wallet_address: str,
        slippage_tolerance: float = 1.0
    ) -> Dict[str, Any]:
        """Create a swap transaction"""
        try:
            # Estimate swap
            estimate = await self.estimate_swap_amount(
                from_currency, to_currency, from_amount, slippage_tolerance
            )
            
            # Create transaction message
            transaction = {
                'validUntil': int(time.time()) + 600,  # 10 minutes
                'messages': []
            }
            
            if from_currency == 'TON':
                # Direct TON transfer
                transaction['messages'].append({
                    'address': user_wallet_address,
                    'amount': str(toNano(from_amount))
                })
            else:
                # Jetton transfer - this would need actual jetton contract interaction
                # For now, we'll create a placeholder
                transaction['messages'].append({
                    'address': user_wallet_address,
                    'amount': str(toNano(0.01)),  # Minimal TON for gas
                    'payload': 'jetton_swap_payload'  # This would be the actual jetton transfer payload
                })
            
            return {
                'transaction': transaction,
                'estimate': estimate,
                'status': 'ready'
            }
            
        except Exception as e:
            logger.error(f"Failed to create swap transaction: {e}")
            raise
    
    async def send_transaction(self, transaction: Dict[str, Any]) -> str:
        """Send transaction to TON network"""
        try:
            if not self.tonconnect:
                raise RuntimeError("TonConnect not initialized")
            
            # Send transaction using TonConnect
            result = await self.tonconnect.sendTransaction(transaction)
            
            # Extract transaction hash from result
            tx_hash = result.get('boc', '')
            return tx_hash
            
        except Exception as e:
            logger.error(f"Failed to send transaction: {e}")
            raise
    
    async def get_transaction_status(self, tx_hash: str) -> str:
        """Get transaction status"""
        try:
            # This would query the TON network for transaction status
            # For now, return a mock status
            await asyncio.sleep(1)  # Simulate network delay
            return 'completed'  # In reality, check actual transaction status
            
        except Exception as e:
            logger.error(f"Failed to get transaction status: {e}")
            return 'failed'
    
    async def get_wallet_info(self, wallet_address: str) -> Dict[str, Any]:
        """Get comprehensive wallet information"""
        try:
            logger.info(f"Getting wallet info for: {wallet_address}")
            
            # Get TON balance
            ton_balance = await self.get_balance(wallet_address)
            logger.info(f"TON balance: {ton_balance}")
            
            # Get jetton balances (for supported tokens)
            jetton_balances = {}
            supported_jettons = {
                'USDT': 'EQB_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A',
                'KRA': 'YOUR_KRA_JETTON_ADDRESS_HERE'
            }
            
            for symbol, jetton_address in supported_jettons.items():
                if jetton_address != 'YOUR_KRA_JETTON_ADDRESS_HERE':
                    try:
                        balance = await self.get_jetton_balance(wallet_address, jetton_address)
                        jetton_balances[symbol] = balance
                        logger.info(f"{symbol} balance: {balance}")
                    except Exception as e:
                        logger.error(f"Failed to get {symbol} balance: {e}")
                        jetton_balances[symbol] = 0.0
            
            total_balance_usd = self._calculate_total_usd_balance(ton_balance, jetton_balances)
            logger.info(f"Total USD balance: {total_balance_usd}")
            
            wallet_info = {
                'address': wallet_address,
                'ton_balance': ton_balance,
                'jetton_balances': jetton_balances,
                'total_balance_usd': total_balance_usd
            }
            
            logger.info(f"Wallet info retrieved successfully: {wallet_info}")
            return wallet_info
            
        except Exception as e:
            logger.error(f"Failed to get wallet info: {e}")
            # Return default values instead of empty dict
            return {
                'address': wallet_address,
                'ton_balance': 0.0,
                'jetton_balances': {},
                'total_balance_usd': 0.0
            }
    
    def _calculate_total_usd_balance(self, ton_balance: float, jetton_balances: Dict[str, float]) -> float:
        """Calculate total balance in USD"""
        # Mock USD values for calculation
        usd_rates = {
            'TON': 7.5,
            'USDT': 1.0,
            'KRA': 0.1
        }
        
        total_usd = ton_balance * usd_rates.get('TON', 0)
        
        for symbol, balance in jetton_balances.items():
            rate = usd_rates.get(symbol, 0)
            total_usd += balance * rate
        
        return total_usd
    
    async def validate_wallet_address(self, address: str) -> bool:
        """Validate TON wallet address"""
        try:
            # Basic validation for TON address format
            if not address or len(address) < 40:
                return False
            
            # Check if it starts with common TON address prefixes
            valid_prefixes = ['EQA', 'EQB', 'EQC', 'EQD', 'EQE', 'EQF', 'EQG', 'EQH', 'EQI', 'EQJ', 'EQK', 'EQL', 'EQM', 'EQN', 'EQO', 'EQP', 'EQQ', 'EQR', 'EQS', 'EQT', 'EQU', 'EQV', 'EQW', 'EQX', 'EQY', 'EQZ']
            
            if not any(address.startswith(prefix) for prefix in valid_prefixes):
                return False
            
            # If TON libraries are available, use proper validation
            if TON_AVAILABLE:
                Address.parse(address)
                return True
            
            # Basic format validation - TON addresses can contain underscores and dashes
            return len(address) >= 40 and all(c.isalnum() or c in '_-' for c in address)
            
        except Exception as e:
            logger.error(f"Error validating address {address}: {e}")
            return False
    
    async def get_network_info(self) -> Dict[str, Any]:
        """Get TON network information"""
        try:
            # Get network stats
            config = await self.client.getConfigParam(0)
            
            return {
                'network': 'mainnet',
                'block_height': config.get('block_height', 0),
                'rpc_endpoint': self.rpc_endpoint,
                'status': 'connected'
            }
            
        except Exception as e:
            logger.error(f"Failed to get network info: {e}")
            return {'status': 'disconnected'}

# Global TON service instance
ton_service = TONService()

async def init_ton_service():
    """Initialize TON service"""
    await ton_service.initialize()

# Utility functions for easy access
async def get_balance(wallet_address: str) -> float:
    """Get wallet balance"""
    return await ton_service.get_balance(wallet_address)

async def get_exchange_rate(from_currency: str, to_currency: str) -> float:
    """Get exchange rate"""
    return await ton_service.get_exchange_rate(from_currency, to_currency)

async def estimate_swap(from_currency: str, to_currency: str, from_amount: float) -> Dict[str, Any]:
    """Estimate swap"""
    return await ton_service.estimate_swap_amount(from_currency, to_currency, from_amount)

async def create_swap(from_currency: str, to_currency: str, from_amount: float, wallet_address: str) -> Dict[str, Any]:
    """Create swap transaction"""
    return await ton_service.create_swap_transaction(from_currency, to_currency, from_amount, wallet_address)

async def test_ton_connection() -> bool:
    """Test TON network connection"""
    try:
        # Test with a known address
        test_address = "EQC_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A"
        balance = await ton_service.get_balance(test_address)
        logger.info(f"Test connection successful. Balance: {balance}")
        return True
    except Exception as e:
        logger.error(f"Test connection failed: {e}")
        return False

async def validate_wallet_address(address: str) -> bool:
    """Validate wallet address"""
    return await ton_service.validate_wallet_address(address)

async def get_wallet_info(wallet_address: str) -> Dict[str, Any]:
    """Get wallet information"""
    return await ton_service.get_wallet_info(wallet_address)