"""
Test script for API
"""
from api_client import PredictionMarketAPI
from config import WALLET_ADDRESS, MARKET_ID

def test_api():
    """Tests main API functions"""
    print("Testing API client...")
    print(f"Wallet: {WALLET_ADDRESS}")
    print(f"Market: {MARKET_ID}\n")
    
    api = PredictionMarketAPI()
    
    # Test 1: Get market bets
    print("1. Getting market bets...")
    try:
        market_bets = api.get_market_bets()
        print(f"   ✅ Success! Got {len(market_bets)} bets")
        if market_bets:
            print(f"   Sample: {market_bets[0]}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print()
    
    # Test 2: Get user bets
    print("2. Getting user bets...")
    try:
        user_bets = api.get_user_bets()
        print(f"   ✅ Success! Got {len(user_bets)} bets")
        if user_bets:
            print(f"   Sample: {user_bets[0]}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print()
    
    # Test 3: Claim daily
    print("3. Daily claim test...")
    try:
        result = api.claim_daily()
        print(f"   ✅ Success! Response: {result}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print()
    
    # Test 4: Place bet (commented for safety)
    print("4. Place bet test (commented out)...")
    print("   Uncomment the code below to test placing a bet")
    # try:
    #     result = api.make_bet("YES", 0.01)
    #     print(f"   ✅ Success! Response: {result}")
    # except Exception as e:
    #     print(f"   ❌ Error: {e}")
    
    print("\nTesting complete!")

if __name__ == "__main__":
    if not WALLET_ADDRESS:
        print("Error: WALLET_ADDRESS not set in .env!")
        print("Create a .env file with your settings.")
    else:
        test_api()
