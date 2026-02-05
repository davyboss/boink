"""
Manager for wallets and proxies
"""
import os
from typing import List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class WalletProxy:
    """Wallet, private key and proxy bundle"""
    wallet_address: str
    private_key: Optional[str] = None
    proxy: Optional[str] = None
    
    def __repr__(self):
        proxy_str = self.proxy if self.proxy else "no proxy"
        key_str = "has key" if self.private_key else "no key"
        return f"WalletProxy(address={self.wallet_address[:10]}..., key={key_str}, proxy={proxy_str})"


class WalletManager:
    """Loads wallets, private keys and proxies from files"""
    
    def __init__(self, wallets_file: str = "wallets.txt", private_keys_file: str = "private_keys.txt", proxies_file: str = "proxies.txt"):
        self.wallets_file = wallets_file
        self.private_keys_file = private_keys_file
        self.proxies_file = proxies_file
        self.wallet_proxies: List[WalletProxy] = []
    
    def load_wallets(self) -> List[str]:
        """Loads list of wallet addresses from file."""
        wallets = []
        
        if not os.path.exists(self.wallets_file):
            print(f"⚠ File {self.wallets_file} not found!")
            return wallets
        
        try:
            with open(self.wallets_file, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    if line.startswith('0x') and len(line) == 42:
                        wallets.append(line)
                    else:
                        print(f"⚠ Line {line_num} in {self.wallets_file} is not a valid wallet address: {line}")
            
            print(f"✓ Loaded {len(wallets)} wallets from {self.wallets_file}")
            return wallets
            
        except Exception as e:
            print(f"❌ Error reading {self.wallets_file}: {e}")
            return wallets
    
    def load_private_keys(self) -> List[str]:
        """Loads list of private keys from file."""
        private_keys = []
        
        if not os.path.exists(self.private_keys_file):
            print(f"⚠ File {self.private_keys_file} not found! Transactions will not be signed.")
            return private_keys
        
        try:
            with open(self.private_keys_file, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    key = line.replace('0x', '')
                    if len(key) == 64 and all(c in '0123456789abcdefABCDEF' for c in key):
                        private_keys.append(line)
                    else:
                        print(f"⚠ Line {line_num} in {self.private_keys_file} is not a valid private key")
            
            print(f"✓ Loaded {len(private_keys)} private keys from {self.private_keys_file}")
            return private_keys
            
        except Exception as e:
            print(f"❌ Error reading {self.private_keys_file}: {e}")
            return private_keys
    
    def load_proxies(self) -> List[str]:
        """Loads list of proxies from file (format: host:port or user:pass@host:port)."""
        proxies = []
        
        if not os.path.exists(self.proxies_file):
            print(f"⚠ File {self.proxies_file} not found. Proxies will not be used.")
            return proxies
        
        try:
            with open(self.proxies_file, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    proxies.append(line)
            
            print(f"✓ Loaded {len(proxies)} proxies from {self.proxies_file}")
            return proxies
            
        except Exception as e:
            print(f"❌ Error reading {self.proxies_file}: {e}")
            return proxies
    
    def get_wallet_proxies(self) -> List[WalletProxy]:
        """
        Loads wallets, private keys and proxies and pairs them by order.
        If private keys exist, addresses are derived from them automatically.
        """
        wallets = self.load_wallets()
        private_keys = self.load_private_keys()
        proxies = self.load_proxies()
        
        if private_keys:
            print("Deriving wallet addresses from private keys...")
            from crypto_utils import verify_address_from_key
            
            extracted_wallets = []
            for i, private_key in enumerate(private_keys, 1):
                try:
                    address = verify_address_from_key(private_key)
                    extracted_wallets.append(address)
                    print(f"  {i}. Derived address: {address}")
                except Exception as e:
                    print(f"  ⚠ Error deriving address from key {i}: {e}")
                    if i <= len(wallets):
                        extracted_wallets.append(wallets[i-1])
                        print(f"     Using address from wallets.txt: {wallets[i-1]}")
                    else:
                        raise ValueError(f"Could not derive address from private key on line {i} and no matching address in wallets.txt!")
            
            if wallets:
                print("\nChecking address match between wallets.txt and private keys...")
                for i, (extracted, wallet_file) in enumerate(zip(extracted_wallets, wallets), 1):
                    if extracted.lower() != wallet_file.lower():
                        print(f"  ⚠ Line {i}: Address from key ({extracted}) does not match wallets.txt ({wallet_file})")
                        print(f"     Using address from private key: {extracted}")
            
            wallets = extracted_wallets
        
        if not wallets and not private_keys:
            raise ValueError(f"No wallets in {self.wallets_file} and no private keys in {self.private_keys_file}!")
        
        if not wallets:
            raise ValueError("Could not derive addresses from private keys!")
        
        wallet_proxies = []
        
        for index, wallet in enumerate(wallets):
            private_key = private_keys[index] if index < len(private_keys) else None
            proxy = proxies[index] if index < len(proxies) else None
            
            wallet_proxy = WalletProxy(
                wallet_address=wallet,
                private_key=private_key,
                proxy=proxy
            )
            wallet_proxies.append(wallet_proxy)
        
        self.wallet_proxies = wallet_proxies
        
        print(f"\n{'='*60}")
        print(f"WALLET, KEY AND PROXY PAIRS:")
        print(f"{'='*60}")
        for i, wp in enumerate(wallet_proxies, 1):
            key_info = "✓ has key" if wp.private_key else "✗ no key"
            proxy_info = wp.proxy if wp.proxy else "no proxy"
            print(f"{i}. {wp.wallet_address[:20]}... -> key: {key_info}, proxy: {proxy_info}")
        print(f"{'='*60}\n")
        
        return wallet_proxies
    
    def format_proxy_for_requests(self, proxy: str) -> dict:
        """Formats proxy string for use with requests."""
        if not proxy:
            return {}
        
        if '@' in proxy:
            auth_part, server_part = proxy.split('@', 1)
            user, password = auth_part.split(':', 1)
            host, port = server_part.split(':', 1)
            proxy_url = f"http://{user}:{password}@{host}:{port}"
        else:
            proxy_url = f"http://{proxy}"
        
        return {
            'http': proxy_url,
            'https': proxy_url
        }
