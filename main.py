"""
Main entry point for automated prediction market trading
"""
from colorama import init, Fore, Style
from mode_manager import ModeManager
from modes import mode_daily, mode_bet, mode_stats

init(autoreset=True)


def print_banner():
    """Prints ASCII banner on startup"""
    banner = f"""
{Fore.WHITE}╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║  _____ _____ _____ _____ _____ _____ _____    ____  _____ _____  ║
║ |   __|     |  _  |_   _|  |  |  _  |     |  |    \\|  _  |     | ║
║ |  |  |  |  |     | | | |     |     | | | |  |  |  |     |  |  | ║
║ |_____|_____|__|__| |_| |__|__|__|__|_|_|_|  |____/|__|__|_____| ║
║                                                                  ║
║                          BOINK Bot                               ║
║                                                                  ║
║                          BY: Goatham                             ║
║                                                                  ║
║                     https://t.me/goathamdao                      ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
"""
    print(banner)


if __name__ == "__main__":
    print_banner()
    
    mode_manager = ModeManager()
    
    while True:
        try:
            mode_manager.show_menu()
            mode = mode_manager.get_mode()
            
            if mode == 0:
                print(f"\n{Fore.CYAN}Exiting program.{Style.RESET_ALL}\n")
                break
            
            elif mode == ModeManager.MODE_SETUP:
                mode_manager.mode_setup()
            
            elif mode in [ModeManager.MODE_DAILY, ModeManager.MODE_BET, ModeManager.MODE_STATS]:
                wallet_proxies = mode_manager.get_wallets()
                
                if not wallet_proxies:
                    print(f"\n{Fore.RED}No wallets to work with.{Style.RESET_ALL}")
                    print(f"{Fore.YELLOW}Use mode 1 to set up wallets.{Style.RESET_ALL}\n")
                    continue
                
                if mode == ModeManager.MODE_DAILY:
                    mode_daily(wallet_proxies)
                
                elif mode == ModeManager.MODE_BET:
                    mode_bet(wallet_proxies)
                
                elif mode == ModeManager.MODE_STATS:
                    mode_stats(wallet_proxies)
            
        except KeyboardInterrupt:
            print(f"\n\n{Fore.YELLOW}Interrupted by user.{Style.RESET_ALL}\n")
            break
        except ValueError as e:
            print(f"\n{Fore.RED}Configuration error: {e}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Please create private_keys.txt with private keys{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Wallet addresses will be derived automatically from keys{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Format: one key per line (hex string, 64 characters){Style.RESET_ALL}\n")
        except Exception as e:
            print(f"\n{Fore.RED}Error: {e}{Style.RESET_ALL}\n")
            import traceback
            traceback.print_exc()
