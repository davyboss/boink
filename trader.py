"""
Core module for automated prediction market trading
"""
import time
import random
import logging
from datetime import datetime
from typing import Optional, List
from colorama import init, Fore, Style
from api_client import PredictionMarketAPI
from wallet_manager import WalletManager, WalletProxy
from config import (
    MIN_BET_AMOUNT, MAX_BET_AMOUNT, MIN_BETS_COUNT, MAX_BETS_COUNT,
    MIN_BET_INTERVAL_SECONDS, MAX_BET_INTERVAL_SECONDS, MARKET_ID, RANDOM_MARKETS
)

init(autoreset=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trader.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class WalletTrader:
    """Trader for a single wallet"""
    
    def __init__(self, wallet_proxy: WalletProxy, available_markets: List[int]):
        self.wallet_proxy = wallet_proxy
        self.wallet_address = wallet_proxy.wallet_address
        self.proxy = wallet_proxy.proxy
        self.available_markets = available_markets
        
        self.api = PredictionMarketAPI(self.wallet_address, self.wallet_proxy.private_key, self.proxy)
        
        self.last_bet_time = 0
        self.last_stats_update = 0
        self.user_stats = None
        self.stats = {
            'total_bets': 0,
            'successful_bets': 0,
            'failed_bets': 0,
            'daily_claims': 0,
        }
    
    def print_status(self, message: str, status: str = "INFO"):
        """Prints formatted status to console"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        wallet_short = self.wallet_address[:10] + "..."
        
        icons = {
            "INFO": "ℹ️",
            "SUCCESS": "✅",
            "WARNING": "⚠️",
            "ERROR": "❌"
        }
        
        colors = {
            "INFO": Fore.CYAN,
            "SUCCESS": Fore.GREEN,
            "WARNING": Fore.YELLOW,
            "ERROR": Fore.RED
        }
        
        icon = icons.get(status, "•")
        color = colors.get(status, Fore.WHITE)
        
        formatted_message = f"{color}┃ {icon} [{timestamp}] [{wallet_short}] {message}{Style.RESET_ALL}"
        print(formatted_message)
        logger.info(f"[{self.wallet_address}] {message}")
    
    def get_random_market(self) -> int:
        """Returns a random available market"""
        if not RANDOM_MARKETS:
            return MARKET_ID
        
        if self.available_markets:
            return random.choice(self.available_markets)
        return MARKET_ID
    
    def analyze_market(self, market_id: int) -> Optional[str]:
        """Analyzes market and returns recommended outcome"""
        try:
            bets = self.api.get_market_bets(market_id)
            
            if not bets:
                return random.choice(["YES", "NO"])
            
            yes_amount = sum(float(bet.get('amount', 0)) for bet in bets if bet.get('outcome', '').upper() == 'YES')
            no_amount = sum(float(bet.get('amount', 0)) for bet in bets if bet.get('outcome', '').upper() == 'NO')
            
            if yes_amount > no_amount:
                return "NO"
            elif no_amount > yes_amount:
                return "YES"
            else:
                return random.choice(["YES", "NO"])
                
        except Exception as e:
            self.print_status(f"Error analyzing market {market_id}: {e}", "ERROR")
            return random.choice(["YES", "NO"])
    
    def make_bet_with_strategy(self, amount: float = None, skip_interval_check: bool = False) -> bool:
        """
        Places a bet using the strategy.
        
        Args:
            amount: Bet amount (if None, random in range)
            skip_interval_check: If True, skip interval check (for multiple bets in one run)
        """
        if amount is None:
            amount = round(random.uniform(MIN_BET_AMOUNT, MAX_BET_AMOUNT), 2)
        
        market_id = self.get_random_market()
        
        current_time = time.time()
        if not skip_interval_check and current_time - self.last_bet_time < MIN_BET_INTERVAL_SECONDS:
            return False
        
        if random.random() < 0.7:
            outcome = self.analyze_market(market_id)
        else:
            outcome = random.choice(["YES", "NO"])
        
        if not outcome:
            outcome = random.choice(["YES", "NO"])
        
        try:
            self.print_status(f"Bet: market {market_id}, {outcome}, amount: {amount}", "INFO")
            result = self.api.make_bet(outcome, amount, market_id)
            
            self.last_bet_time = current_time
            self.stats['total_bets'] += 1
            self.stats['successful_bets'] += 1
            
            self.print_status(f"Bet placed successfully!", "SUCCESS")
            return True
            
        except Exception as e:
            self.stats['total_bets'] += 1
            self.stats['failed_bets'] += 1
            self.print_status(f"Error placing bet: {e}", "ERROR")
            return False
    
    def claim_daily_reward(self) -> bool:
        """Claims daily reward"""
        try:
            self.print_status("Claiming daily reward...", "INFO")
            result = self.api.claim_daily()
            
            self.stats['daily_claims'] += 1
            self.print_status(f"Daily reward claimed!", "SUCCESS")
            return True
            
        except Exception as e:
            error_msg = str(e).lower()
            if "already" in error_msg:
                self.print_status("Daily reward already claimed", "WARNING")
            else:
                self.print_status(f"Error claiming daily: {e}", "ERROR")
            return False
    
    def update_user_stats(self) -> bool:
        """Updates user stats from server (XP etc.)"""
        try:
            stats = self.api.get_user_stats()
            self.user_stats = stats
            self.last_stats_update = time.time()
            
            xp = stats.get('xp', stats.get('XP', stats.get('experience', 0)))
            level = stats.get('level', stats.get('Level', 0))
            
            self.print_status(f"Stats: XP={xp}, Level={level}", "INFO")
            return True
            
        except Exception as e:
            self.print_status(f"Error getting stats: {e}", "ERROR")
            return False
    
class AutoTrader:
    """Main class for managing multiple wallets"""
    
    def __init__(self):
        wm = WalletManager()
        self.wallet_proxies = wm.get_wallet_proxies()
        
        if not self.wallet_proxies:
            raise ValueError("No wallets found in wallets.txt!")
        
        self.available_markets = [MARKET_ID]
        if RANDOM_MARKETS:
            self.print_status("Finding available markets...", "INFO")
            first_api = PredictionMarketAPI(self.wallet_proxies[0].wallet_address, self.wallet_proxies[0].proxy)
            for market_id in range(1, 50):
                if first_api.is_market_available(market_id):
                    self.available_markets.append(market_id)
                if len(self.available_markets) >= 20:
                    break
        
        self.traders = [
            WalletTrader(wp, self.available_markets) 
            for wp in self.wallet_proxies
        ]
        
        self.global_stats = {
            'total_bets': 0,
            'successful_bets': 0,
            'failed_bets': 0,
            'daily_claims': 0,
        }
    
    def print_status(self, message: str, status: str = "INFO"):
        """Prints formatted status to console"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        icons = {
            "INFO": "ℹ️",
            "SUCCESS": "✅",
            "WARNING": "⚠️",
            "ERROR": "❌"
        }
        
        colors = {
            "INFO": Fore.CYAN,
            "SUCCESS": Fore.GREEN,
            "WARNING": Fore.YELLOW,
            "ERROR": Fore.RED
        }
        
        icon = icons.get(status, "•")
        color = colors.get(status, Fore.WHITE)
        
        formatted_message = f"{color}┃ {icon} [{timestamp}] [GLOBAL] {message}{Style.RESET_ALL}"
        print(formatted_message)
        logger.info(f"[GLOBAL] {message}")
    
    def print_stats(self):
        """Prints overall statistics"""
        total_bets = sum(t.stats['total_bets'] for t in self.traders)
        successful_bets = sum(t.stats['successful_bets'] for t in self.traders)
        failed_bets = sum(t.stats['failed_bets'] for t in self.traders)
        daily_claims = sum(t.stats['daily_claims'] for t in self.traders)
        print(f"\n{Fore.MAGENTA}{'╔' + '═'*58 + '╗'}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}║{'📊 OVERALL STATISTICS':^58}║{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'╠' + '═'*58 + '╣'}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}║{'Active wallets:':<35} {Fore.YELLOW}{len(self.traders):>21}{Style.RESET_ALL}{Fore.MAGENTA}║{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}║{'Total bets:':<35} {Fore.CYAN}{total_bets:>21}{Style.RESET_ALL}{Fore.MAGENTA}║{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}║{'Successful:':<35} {Fore.GREEN}{successful_bets:>21}{Style.RESET_ALL}{Fore.MAGENTA}║{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}║{'Failed:':<35} {Fore.RED}{failed_bets:>21}{Style.RESET_ALL}{Fore.MAGENTA}║{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}║{'Daily claims:':<35} {Fore.CYAN}{daily_claims:>21}{Style.RESET_ALL}{Fore.MAGENTA}║{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}║{'Available markets:':<35} {Fore.YELLOW}{len(self.available_markets):>21}{Style.RESET_ALL}{Fore.MAGENTA}║{Style.RESET_ALL}")
        
        if self.traders:
            print(f"{Fore.MAGENTA}{'╠' + '═'*58 + '╣'}{Style.RESET_ALL}")
            print(f"{Fore.MAGENTA}║{'💼 WALLET STATISTICS:':^58}║{Style.RESET_ALL}")
            print(f"{Fore.MAGENTA}{'╠' + '═'*58 + '╣'}{Style.RESET_ALL}")
            for i, trader in enumerate(self.traders, 1):
                wallet_short = trader.wallet_address[:10] + "..."
                if trader.user_stats:
                    stats_dict = trader.user_stats.get('stats', trader.user_stats) if isinstance(trader.user_stats, dict) else {}
                    xp = stats_dict.get('xp', stats_dict.get('XP', stats_dict.get('experience', 'N/A')))
                    level = stats_dict.get('level', stats_dict.get('Level', 'N/A'))
                    info = f"  {i}. {wallet_short} - XP: {xp}, Level: {level}"
                    print(f"{Fore.MAGENTA}║{info:<58}{Fore.MAGENTA}║{Style.RESET_ALL}")
                else:
                    info = f"  {i}. {wallet_short} - Stats not loaded"
                    print(f"{Fore.MAGENTA}║{info:<58}{Fore.MAGENTA}║{Style.RESET_ALL}")
        
        print(f"{Fore.MAGENTA}{'╚' + '═'*58 + '╝'}{Style.RESET_ALL}\n")
    
    def run(self):
        """Main trading loop"""
        self.print_status("="*60, "INFO")
        self.print_status("STARTING AUTOMATED TRADING", "INFO")
        self.print_status("="*60, "INFO")
        self.print_status(f"Wallets: {len(self.traders)}", "INFO")
        self.print_status(f"Mode: {'Random markets' if RANDOM_MARKETS else f'Market {MARKET_ID}'}", "INFO")
        self.print_status(f"Interval between iterations: {MIN_BET_INTERVAL_SECONDS} - {MAX_BET_INTERVAL_SECONDS} sec", "INFO")
        self.print_status(f"Bet amounts: {MIN_BET_AMOUNT} - {MAX_BET_AMOUNT}", "INFO")
        self.print_status(f"Bets per iteration: {MIN_BETS_COUNT} - {MAX_BETS_COUNT}", "INFO")
        self.print_status("="*60, "INFO")
        
        self.print_status("\n[STEP 0] Getting wallet stats...", "INFO")
        for trader in self.traders:
            trader.update_user_stats()
            time.sleep(1)
        
        self.print_status("\n[STEP 2] Starting automated trading...", "INFO")
        self.print_status("Press Ctrl+C to stop\n", "INFO")
        
        try:
            iteration = 0
            while True:
                iteration += 1
                
                for trader in self.traders:
                    bets_count = random.randint(MIN_BETS_COUNT, MAX_BETS_COUNT)
                    self.print_status(f"Iteration #{iteration}: making {bets_count} bets", "INFO")
                    
                    for bet_num in range(bets_count):
                        trader.make_bet_with_strategy()
                        if bet_num < bets_count - 1:
                            time.sleep(2)
                    time.sleep(1)
                
                if iteration % 5 == 0:
                    for trader in self.traders:
                        trader.update_user_stats()
                        time.sleep(0.5)
                
                if iteration % 10 == 0:
                    self.print_stats()
                
                time.sleep(5)
                
        except KeyboardInterrupt:
            self.print_status("\nStopping trading...", "WARNING")
            self.print_stats()
        except Exception as e:
            self.print_status(f"Critical error: {e}", "ERROR")
            self.print_stats()
            raise
