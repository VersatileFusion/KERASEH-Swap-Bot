"""
Test suite for TON Service
Tests smart contract integration and transaction processing
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from services.ton_service import TONService, init_ton_service

class TestTONService:
    """Test cases for TON Service"""
    
    @pytest.fixture
    async def ton_service(self):
        """Create TON service instance for testing"""
        service = TONService()
        await service.initialize()
        return service
    
    @pytest.mark.asyncio
    async def test_initialize(self):
        """Test TON service initialization"""
        service = TONService()
        await service.initialize()
        assert service.client is not None
        assert service.tonconnect is not None
    
    @pytest.mark.asyncio
    async def test_validate_wallet_address(self, ton_service):
        """Test wallet address validation"""
        # Valid addresses
        valid_addresses = [
            "EQC_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A",
            "EQD0vdSA_NedR9uvNH89SxdLF2um0lP3LqOy3jpKLuB8_s0r",
            "EQA0PXDtRCx0W8AdSEpvn4VcSCd4iSdWShdHboW6aT1T4u5E"
        ]
        
        for address in valid_addresses:
            assert await ton_service.validate_wallet_address(address) == True
        
        # Invalid addresses
        invalid_addresses = [
            "invalid_address",
            "123456789",
            "",
            "EQC_invalid"
        ]
        
        for address in invalid_addresses:
            assert await ton_service.validate_wallet_address(address) == False
    
    @pytest.mark.asyncio
    async def test_get_balance(self, ton_service):
        """Test getting wallet balance"""
        # Mock the client.getBalance method
        with patch.object(ton_service.client, 'getBalance', new_callable=AsyncMock) as mock_balance:
            mock_balance.return_value = 1000000000  # 1 TON in nanotons
            
            balance = await ton_service.get_balance("EQC_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A")
            assert balance == 1.0  # Should be converted from nanotons
    
    @pytest.mark.asyncio
    async def test_get_exchange_rate(self, ton_service):
        """Test getting exchange rates"""
        # Test TON to USDT rate
        rate = await ton_service.get_exchange_rate("TON", "USDT")
        assert rate > 0
        assert isinstance(rate, float)
        
        # Test USDT to TON rate (should be inverse)
        rate_inverse = await ton_service.get_exchange_rate("USDT", "TON")
        assert rate_inverse > 0
        assert isinstance(rate_inverse, float)
    
    @pytest.mark.asyncio
    async def test_estimate_swap_amount(self, ton_service):
        """Test swap amount estimation"""
        estimate = await ton_service.estimate_swap_amount(
            from_currency="TON",
            to_currency="USDT",
            from_amount=10.0,
            slippage_tolerance=1.0
        )
        
        assert 'from_amount' in estimate
        assert 'to_amount' in estimate
        assert 'rate' in estimate
        assert 'price_impact' in estimate
        assert 'min_received' in estimate
        assert 'estimated_fee' in estimate
        
        assert estimate['from_amount'] == 10.0
        assert estimate['to_amount'] > 0
        assert estimate['rate'] > 0
        assert estimate['price_impact'] >= 0
        assert estimate['min_received'] > 0
        assert estimate['estimated_fee'] > 0
    
    @pytest.mark.asyncio
    async def test_create_swap_transaction(self, ton_service):
        """Test creating swap transaction"""
        transaction = await ton_service.create_swap_transaction(
            from_currency="TON",
            to_currency="USDT",
            from_amount=5.0,
            user_wallet_address="EQC_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A",
            slippage_tolerance=1.0
        )
        
        assert 'transaction' in transaction
        assert 'estimate' in transaction
        assert 'status' in transaction
        
        assert transaction['status'] == 'ready'
        assert 'messages' in transaction['transaction']
        assert len(transaction['transaction']['messages']) > 0
    
    @pytest.mark.asyncio
    async def test_get_wallet_info(self, ton_service):
        """Test getting wallet information"""
        with patch.object(ton_service, 'get_balance', new_callable=AsyncMock) as mock_balance:
            with patch.object(ton_service, 'get_jetton_balance', new_callable=AsyncMock) as mock_jetton:
                mock_balance.return_value = 10.5
                mock_jetton.return_value = 1000.0
                
                wallet_info = await ton_service.get_wallet_info("EQC_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A")
                
                assert 'address' in wallet_info
                assert 'ton_balance' in wallet_info
                assert 'jetton_balances' in wallet_info
                assert 'total_balance_usd' in wallet_info
                
                assert wallet_info['ton_balance'] == 10.5
                assert isinstance(wallet_info['jetton_balances'], dict)
                assert wallet_info['total_balance_usd'] > 0
    
    @pytest.mark.asyncio
    async def test_network_info(self, ton_service):
        """Test getting network information"""
        with patch.object(ton_service.client, 'getConfigParam', new_callable=AsyncMock) as mock_config:
            mock_config.return_value = {'block_height': 12345}
            
            network_info = await ton_service.get_network_info()
            
            assert 'network' in network_info
            assert 'status' in network_info
            assert network_info['status'] == 'connected'
    
    @pytest.mark.asyncio
    async def test_error_handling(self, ton_service):
        """Test error handling in various scenarios"""
        # Test invalid wallet address
        balance = await ton_service.get_balance("invalid_address")
        assert balance == 0.0
        
        # Test invalid currency pair
        rate = await ton_service.get_exchange_rate("INVALID", "CURRENCY")
        assert rate == 0.0
        
        # Test network disconnection
        with patch.object(ton_service.client, 'getBalance', side_effect=Exception("Network error")):
            balance = await ton_service.get_balance("EQC_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A")
            assert balance == 0.0

class TestIntegration:
    """Integration tests for TON service"""
    
    @pytest.mark.asyncio
    async def test_full_swap_flow(self):
        """Test complete swap flow from start to finish"""
        service = TONService()
        await service.initialize()
        
        # Test wallet validation
        wallet_address = "EQC_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A"
        assert await service.validate_wallet_address(wallet_address) == True
        
        # Test rate calculation
        rate = await service.get_exchange_rate("TON", "USDT")
        assert rate > 0
        
        # Test swap estimation
        estimate = await service.estimate_swap_amount("TON", "USDT", 1.0)
        assert estimate['to_amount'] > 0
        
        # Test transaction creation
        transaction = await service.create_swap_transaction("TON", "USDT", 1.0, wallet_address)
        assert transaction['status'] == 'ready'
    
    @pytest.mark.asyncio
    async def test_jetton_operations(self):
        """Test jetton-specific operations"""
        service = TONService()
        await service.initialize()
        
        # Test jetton balance (this will fail with mock data, but tests the flow)
        jetton_balance = await service.get_jetton_balance(
            "EQC_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A",
            "EQB_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A"
        )
        # Should return 0 for invalid jetton address
        assert jetton_balance == 0.0

# Performance tests
class TestPerformance:
    """Performance tests for TON service"""
    
    @pytest.mark.asyncio
    async def test_concurrent_requests(self):
        """Test handling multiple concurrent requests"""
        service = TONService()
        await service.initialize()
        
        # Create multiple concurrent balance requests
        tasks = []
        for i in range(10):
            task = service.get_balance(f"EQC_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A")
            tasks.append(task)
        
        # Execute all requests concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # All should complete without errors
        for result in results:
            assert not isinstance(result, Exception)
    
    @pytest.mark.asyncio
    async def test_rate_limiting(self):
        """Test rate limiting for API calls"""
        service = TONService()
        await service.initialize()
        
        start_time = asyncio.get_event_loop().time()
        
        # Make multiple rate requests
        for i in range(5):
            await service.get_exchange_rate("TON", "USDT")
        
        end_time = asyncio.get_event_loop().time()
        
        # Should complete within reasonable time
        assert (end_time - start_time) < 10.0

# Mock data for testing
MOCK_WALLET_DATA = {
    "address": "EQC_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A",
    "ton_balance": 10.5,
    "jetton_balances": {
        "USDT": 1000.0,
        "KRA": 5000.0
    }
}

MOCK_EXCHANGE_RATES = {
    ("TON", "USDT"): 7.5,
    ("USDT", "TON"): 0.133,
    ("TON", "KRA"): 75.0,
    ("KRA", "TON"): 0.013
}

# Fixtures for pytest
@pytest.fixture
def mock_ton_client():
    """Mock TON client for testing"""
    client = Mock()
    client.getBalance = AsyncMock(return_value=1000000000)  # 1 TON
    client.getConfigParam = AsyncMock(return_value={'block_height': 12345})
    return client

@pytest.fixture
def mock_tonconnect():
    """Mock TonConnect for testing"""
    tonconnect = Mock()
    tonconnect.sendTransaction = AsyncMock(return_value={'boc': 'mock_tx_hash'})
    return tonconnect

if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])