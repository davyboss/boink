"""
Configuration for automated prediction market trading
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API settings
API_BASE_URL = "https://inkpredict.vercel.app/api"
MARKET_ID = 109

# Wallet settings
# Wallets are loaded from wallets.txt / private_keys.txt
# WALLET_ADDRESS kept for backward compatibility
WALLET_ADDRESS = os.getenv("WALLET_ADDRESS", "")

# Trading settings
MIN_BET_AMOUNT = float(os.getenv("MIN_BET_AMOUNT", "0.01"))  # Minimum bet amount
MAX_BET_AMOUNT = float(os.getenv("MAX_BET_AMOUNT", "1.0"))  # Maximum bet amount
MIN_BETS_COUNT = int(os.getenv("MIN_BETS_COUNT", "1"))  # Minimum bets per iteration
MAX_BETS_COUNT = int(os.getenv("MAX_BETS_COUNT", "3"))  # Maximum bets per iteration
MIN_BET_INTERVAL_SECONDS = int(os.getenv("MIN_BET_INTERVAL_SECONDS", "50"))  # Min interval between iterations (seconds)
MAX_BET_INTERVAL_SECONDS = int(os.getenv("MAX_BET_INTERVAL_SECONDS", "70"))  # Max interval between iterations (seconds)
RANDOM_MARKETS = os.getenv("RANDOM_MARKETS", "true").lower() == "true"  # Use random markets

# Referral settings
REFERRAL_CODE = "BA08NOBF"  # Referral code for new account registration

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
