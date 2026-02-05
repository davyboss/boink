"""
Mode manager for the bot
"""
import os
from typing import List, Optional
from colorama import init, Fore, Style
from wallet_manager import WalletManager
from crypto_utils import verify_address_from_key

init(autoreset=True)


class ModeManager:
    """Manages bot operation modes"""
    
    MODE_SETUP = 1   # Setup: enter keys and proxies
    MODE_DAILY = 2   # Daily reward claim
    MODE_BET = 3     # Betting
    MODE_STATS = 4   # Statistics
    
    def __init__(self):
        self.wallet_manager = WalletManager()
    
    def show_menu(self):
        """Shows mode selection menu"""
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}  PREDICTION MARKET BOT")
        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")
        print(f"{Fore.YELLOW}Select mode:{Style.RESET_ALL}\n")
        print(f"{Fore.GREEN}[1]{Style.RESET_ALL} Setup: Enter private keys and proxies")
        print(f"{Fore.GREEN}[2]{Style.RESET_ALL} Daily: Claim daily reward")
        print(f"{Fore.GREEN}[3]{Style.RESET_ALL} Bets: Automated trading")
        print(f"{Fore.GREEN}[4]{Style.RESET_ALL} Stats: Collect XP and achievements")
        print(f"{Fore.GREEN}[0]{Style.RESET_ALL} Exit\n")
    
    def get_mode(self) -> int:
        """Gets user's mode choice"""
        while True:
            try:
                choice = input(f"{Fore.CYAN}Your choice: {Style.RESET_ALL}").strip()
                mode = int(choice)
                if mode in [0, 1, 2, 3, 4]:
                    return mode
                else:
                    print(f"{Fore.RED}Invalid choice. Enter a number from 0 to 4.{Style.RESET_ALL}")
            except ValueError:
                print(f"{Fore.RED}Please enter a number.{Style.RESET_ALL}")
    
    def mode_setup(self):
        """Mode 1: Setup - read keys and proxies from files"""
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}  SETUP MODE")
        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")
        
        private_keys = []
        if os.path.exists('private_keys.txt'):
            print(f"{Fore.YELLOW}Reading private keys from private_keys.txt...{Style.RESET_ALL}")
            try:
                with open('private_keys.txt', 'r', encoding='utf-8') as f:
                    for line_num, line in enumerate(f, 1):
                        key = line.strip()
                        if not key or key.startswith('#'):
                            continue
                        if key.startswith('0x'):
                            key = key[2:]
                        if len(key) != 64:
                            print(f"{Fore.RED}⚠ Line {line_num}: Invalid key length (must be 64 chars, skipping){Style.RESET_ALL}")
                            continue
                        try:
                            int(key, 16)
                        except ValueError:
                            print(f"{Fore.RED}⚠ Line {line_num}: Invalid key format (not hex), skipping{Style.RESET_ALL}")
                            continue
                        private_keys.append(key)
            except Exception as e:
                print(f"{Fore.RED}Error reading private_keys.txt: {e}{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}⚠ File private_keys.txt not found.{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Create private_keys.txt and add private keys (one per line).{Style.RESET_ALL}\n")
            return
        
        if not private_keys:
            print(f"{Fore.RED}No valid private keys found in file.{Style.RESET_ALL}\n")
            return
        
        proxies = []
        if os.path.exists('proxies.txt'):
            print(f"{Fore.YELLOW}Reading proxies from proxies.txt...{Style.RESET_ALL}")
            try:
                with open('proxies.txt', 'r', encoding='utf-8') as f:
                    for line in f:
                        proxy = line.strip()
                        if not proxy or proxy.startswith('#'):
                            proxies.append(None)
                        else:
                            proxies.append(proxy)
            except Exception as e:
                print(f"{Fore.RED}Error reading proxies.txt: {e}{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}⚠ File proxies.txt not found. Proxies will not be used.{Style.RESET_ALL}")
        
        while len(proxies) < len(private_keys):
            proxies.append(None)
        
        print(f"\n{Fore.GREEN}✓ Data loaded!")
        print(f"  - Private keys: {len(private_keys)}")
        print(f"  - Proxies: {sum(1 for p in proxies if p)}{Style.RESET_ALL}\n")
        
        print(f"{Fore.CYAN}Derived wallet addresses:{Style.RESET_ALL}")
        valid_wallets = []
        for i, key in enumerate(private_keys, 1):
            try:
                address = verify_address_from_key(key)
                proxy_info = f" (proxy: {proxies[i-1]})" if proxies[i-1] else " (no proxy)"
                print(f"  {Fore.GREEN}{i}. {address}{Style.RESET_ALL}{proxy_info}")
                valid_wallets.append((address, key, proxies[i-1] if i <= len(proxies) else None))
            except Exception as e:
                print(f"  {Fore.RED}{i}. Error deriving address: {e}{Style.RESET_ALL}")
        
        if valid_wallets:
            print(f"\n{Fore.GREEN}✓ Successfully loaded {len(valid_wallets)} wallets{Style.RESET_ALL}")
        else:
            print(f"\n{Fore.RED}✗ Failed to load any wallets{Style.RESET_ALL}")
        
        print()
    
    def get_wallets(self) -> List:
        """Returns list of wallets for operation"""
        try:
            return self.wallet_manager.get_wallet_proxies()
        except ValueError as e:
            print(f"{Fore.RED}Error: {e}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Use mode 1 to set up wallets.{Style.RESET_ALL}")
            return []
