"""
Bot operation mode implementations
"""
import time
import random
from typing import List
from colorama import init, Fore, Style
from api_client import PredictionMarketAPI
from wallet_manager import WalletProxy

init(autoreset=True)


def mode_daily(wallet_proxies: List[WalletProxy]):
    """Mode 2: Claim daily reward with cooldown check"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}  MODE: DAILY")
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")
    
    if not wallet_proxies:
        print(f"{Fore.RED}No wallets to work with. Use mode 1 for setup.{Style.RESET_ALL}")
        return
    
    for i, wallet_proxy in enumerate(wallet_proxies, 1):
        print(f"\n{Fore.YELLOW}[{i}/{len(wallet_proxies)}] Wallet: {wallet_proxy.wallet_address[:10]}...{Style.RESET_ALL}")
        
        api = PredictionMarketAPI(
            wallet_proxy.wallet_address,
            wallet_proxy.private_key,
            wallet_proxy.proxy
        )
        
        REFERRAL_CODE = "BA08NOBF"
        if REFERRAL_CODE:
            try:
                print(f"  Registering with referral code {REFERRAL_CODE}...")
                api.register_with_referral(REFERRAL_CODE)
                print(f"  {Fore.GREEN}✓ Referral code set{Style.RESET_ALL}")
            except Exception as e:
                print(f"  {Fore.YELLOW}⚠ Failed to set referral code: {e}{Style.RESET_ALL}")
        
        try:
            print(f"  Checking cooldown...")
            cd_info = api.check_daily_cooldown(wallet_proxy.wallet_address)
            
            if cd_info is not None:
                print(f"  {Fore.YELLOW}⚠ Daily on cooldown, skipping{Style.RESET_ALL}")
                continue
            
            print(f"  Claiming daily...")
            result = api.claim_daily(wallet_proxy.wallet_address)
            
            print(f"  {Fore.GREEN}✓ Daily claimed successfully!{Style.RESET_ALL}")
            if isinstance(result, dict) and 'message' in result:
                print(f"    Message: {result['message']}")
                    
        except Exception as e:
            error_msg = str(e)
            error_lower = error_msg.lower()
            if 'cooldown' in error_lower or 'already claimed' in error_lower or 'come back tomorrow' in error_lower:
                print(f"  {Fore.YELLOW}⚠ {error_msg}{Style.RESET_ALL}")
            else:
                print(f"  {Fore.RED}✗ Error: {error_msg}{Style.RESET_ALL}")
        
        if i < len(wallet_proxies):
            time.sleep(2)
    
    print(f"\n{Fore.CYAN}Done.{Style.RESET_ALL}\n")


def mode_stats(wallet_proxies: List[WalletProxy]):
    """Mode 4: Collect stats for all accounts"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}  MODE: STATISTICS")
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")
    
    if not wallet_proxies:
        print(f"{Fore.RED}No wallets to work with. Use mode 1 for setup.{Style.RESET_ALL}")
        return
    
    stats_data = []
    total_xp = 0
    
    print(f"{Fore.YELLOW}Collecting stats for {len(wallet_proxies)} wallets...{Style.RESET_ALL}\n")
    
    for i, wallet_proxy in enumerate(wallet_proxies, 1):
        wallet_address = wallet_proxy.wallet_address
        print(f"[{i}/{len(wallet_proxies)}] {wallet_address[:10]}...", end=" ", flush=True)
        
        api = PredictionMarketAPI(
            wallet_proxy.wallet_address,
            wallet_proxy.private_key,
            wallet_proxy.proxy
        )
        
        xp = 0
        
        try:
            stats = api.get_user_stats(wallet_address)
            
            if stats and isinstance(stats, dict):
                stats_dict = stats.get('stats', stats)
                if isinstance(stats_dict, dict):
                    xp = (stats_dict.get('xp') or stats_dict.get('XP') or stats_dict.get('experience') or 
                          stats_dict.get('Experience') or stats_dict.get('points') or stats_dict.get('Points') or
                          stats_dict.get('totalXp') or stats_dict.get('totalXP') or stats_dict.get('total_xp'))
                    if xp is None:
                        xp = 0
                    else:
                        try:
                            xp = int(float(xp)) if isinstance(xp, (int, float, str)) else 0
                        except (ValueError, TypeError):
                            xp = 0
                else:
                    xp = 0
            else:
                xp = 0
        except Exception as e:
            print(f"{Fore.RED}✗ Error getting XP: {e}{Style.RESET_ALL}")
            import traceback
            traceback.print_exc()
            xp = 0
        
        stats_data.append({
            'address': wallet_address,
            'xp': xp
        })
        
        total_xp += xp
        print(f"{Fore.GREEN}✓{Style.RESET_ALL} XP: {Fore.CYAN}{xp}{Style.RESET_ALL}")
        
        if i < len(wallet_proxies):
            time.sleep(1)
    
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}  TOTAL STATISTICS")
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")
    
    print(f"{Fore.YELLOW}Total wallets:{Style.RESET_ALL} {len(wallet_proxies)}")
    print(f"{Fore.YELLOW}Total XP:{Style.RESET_ALL} {Fore.CYAN}{total_xp}{Style.RESET_ALL}")
    
    if len(wallet_proxies) > 0:
        avg_xp = total_xp / len(wallet_proxies)
        print(f"{Fore.YELLOW}Average XP per wallet:{Style.RESET_ALL} {Fore.CYAN}{avg_xp:.2f}{Style.RESET_ALL}")
    
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}  DETAILED STATISTICS")
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")
    
    print(f"{Fore.YELLOW}{'#':<4} {'Address':<45} {'XP':<12}{Style.RESET_ALL}")
    print(f"{'-'*65}")
    
    for i, data in enumerate(stats_data, 1):
        xp_str = str(data['xp'])
        print(f"{i:<4} {data['address']:<45} {xp_str:<12}")
    
    print(f"\n{Fore.CYAN}Done.{Style.RESET_ALL}\n")


def mode_bet(wallet_proxies: List[WalletProxy], available_markets: List[int] = None):
    """Mode 3: Automated betting"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}  MODE: BETS")
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")
    
    if not wallet_proxies:
        print(f"{Fore.RED}No wallets to work with. Use mode 1 for setup.{Style.RESET_ALL}")
        return
    
    from trader import WalletTrader
    from config import MIN_BET_AMOUNT, MAX_BET_AMOUNT, MIN_BETS_COUNT, MAX_BETS_COUNT, MIN_BET_INTERVAL_SECONDS, MAX_BET_INTERVAL_SECONDS, RANDOM_MARKETS, MARKET_ID
    
    if available_markets is None:
        if RANDOM_MARKETS:
            print(f"Finding available markets...")
            sample_api = PredictionMarketAPI(wallet_proxies[0].wallet_address, None, None)
            available_markets = sample_api.get_available_markets(1, 200)
            if available_markets:
                print(f"{Fore.GREEN}✓ Markets found: {len(available_markets)}{Style.RESET_ALL}")
            else:
                available_markets = [MARKET_ID]
                print(f"{Fore.YELLOW}⚠ Using default market: {MARKET_ID}{Style.RESET_ALL}")
        else:
            available_markets = [MARKET_ID]
    
    print(f"\n{Fore.YELLOW}Starting automated betting...{Style.RESET_ALL}")
    print(f"  Interval between bets: {MIN_BET_INTERVAL_SECONDS} - {MAX_BET_INTERVAL_SECONDS} sec")
    print(f"  Bet amount range: {MIN_BET_AMOUNT} - {MAX_BET_AMOUNT}")
    print(f"  Bets per iteration: {MIN_BETS_COUNT} - {MAX_BETS_COUNT}")
    print(f"  Markets: {len(available_markets)}")
    print(f"  Wallets: {len(wallet_proxies)}\n")
    
    traders = []
    REFERRAL_CODE = "BA08NOBF"
    for i, wallet_proxy in enumerate(wallet_proxies, 1):
        if REFERRAL_CODE:
            try:
                print(f"[{i}/{len(wallet_proxies)}] Registering wallet {wallet_proxy.wallet_address[:10]}... with referral code {REFERRAL_CODE}...")
                api = PredictionMarketAPI(wallet_proxy.wallet_address, wallet_proxy.private_key, wallet_proxy.proxy)
                api.register_with_referral(REFERRAL_CODE)
                print(f"{Fore.GREEN}✓ Referral code set{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.YELLOW}⚠ Failed to set referral code: {e}{Style.RESET_ALL}")
        
        trader = WalletTrader(wallet_proxy, available_markets)
        traders.append(trader)
    
    try:
        iteration = 1
        print(f"\n{Fore.CYAN}[Iteration #{iteration}]{Style.RESET_ALL}")
        
        for trader in traders:
            try:
                bets_count = random.randint(MIN_BETS_COUNT, MAX_BETS_COUNT)
                trader.print_status(f"Making {bets_count} bets this run", "INFO")
                
                for bet_num in range(bets_count):
                    trader.make_bet_with_strategy(skip_interval_check=True)
                    if bet_num < bets_count - 1:
                        delay = random.randint(MIN_BET_INTERVAL_SECONDS, MAX_BET_INTERVAL_SECONDS)
                        print(f"{Fore.YELLOW}Waiting {delay} seconds until next bet...{Style.RESET_ALL}")
                        time.sleep(delay)
            except Exception as e:
                trader.print_status(f"Bet error: {e}", "ERROR")
                import traceback
                traceback.print_exc()
        
        print(f"\n{Fore.CYAN}Final statistics:{Style.RESET_ALL}")
        total_bets = sum(t.stats['total_bets'] for t in traders)
        successful_bets = sum(t.stats['successful_bets'] for t in traders)
        failed_bets = sum(t.stats['failed_bets'] for t in traders)
        
        print(f"  Total bets: {total_bets}")
        print(f"  Successful: {Fore.GREEN}{successful_bets}{Style.RESET_ALL}")
        print(f"  Failed: {Fore.RED}{failed_bets}{Style.RESET_ALL}")
        if total_bets > 0:
            success_rate = (successful_bets / total_bets) * 100
            print(f"  Success rate: {Fore.CYAN}{success_rate:.1f}%{Style.RESET_ALL}")
            
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}Stopped by user.{Style.RESET_ALL}")
