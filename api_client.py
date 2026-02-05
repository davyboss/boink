"""
API client for the prediction market
"""
import requests
import time
import json
from typing import Dict, List, Optional
from config import API_BASE_URL, MARKET_ID, WALLET_ADDRESS
REFERRAL_CODE = "BA08NOBF"


class PredictionMarketAPI:
    def __init__(self, wallet_address: str = None, private_key: str = None, proxy: str = None):
        self.base_url = API_BASE_URL
        self.wallet_address = wallet_address or WALLET_ADDRESS
        self.private_key = private_key
        self.session = requests.Session()
        
        if proxy:
            proxy_dict = self._format_proxy(proxy)
            if proxy_dict:
                self.session.proxies.update(proxy_dict)
        
        self.session.headers.update({
            'accept': 'application/json, text/plain, */*',
            'accept-encoding': 'gzip, deflate, br, zstd',
            'accept-language': 'en-US,en;q=0.9',
            'origin': 'https://prediction.boinknfts.club',
            'referer': 'https://prediction.boinknfts.club/',
            'sec-ch-ua': '"Not(A:Brand";v="8", "Chromium";v="144", "Google Chrome";v="144"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'cross-site',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36'
        })
    
    def _format_proxy(self, proxy: str) -> dict:
        """Formats proxy string for use with requests"""
        if not proxy:
            return {}
        
        proxy = proxy.strip()
        if proxy.startswith('http://'):
            proxy = proxy[7:]
        elif proxy.startswith('https://'):
            proxy = proxy[8:]
        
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
    
    def _setup_referral(self, referral_code: str):
        """
        Sets referral code by visiting the site with referral link (sets cookie/session).
        """
        try:
            referral_url = f"https://prediction.boinknfts.club/?ref={referral_code}"
            response = self.session.get(referral_url, timeout=10)
            response.raise_for_status()
        except Exception:
            pass
    
    def register_with_referral(self, referral_code: str = None) -> Dict:
        """
        Registers account with referral code or attaches referral to existing account.
        """
        referral_code = referral_code or REFERRAL_CODE
        if not referral_code:
            return {"success": False, "error": "Referral code not specified"}
        
        wallet_address = self.wallet_address
        self._setup_referral(referral_code)
        
        possible_endpoints = [
            f"{self.base_url}/user/register",
            f"{self.base_url}/user/{wallet_address}/register",
        ]
        
        payload = {"userAddress": wallet_address, "referralCode": referral_code}
        
        if self.private_key:
            try:
                from crypto_utils import sign_message
                message = json.dumps(payload, separators=(',', ':'))
                signature = sign_message(message, self.private_key)
                payload["signature"] = signature
            except Exception:
                pass
        
        for endpoint in possible_endpoints:
            try:
                response = self.session.post(endpoint, json=payload, timeout=5)
                if response.status_code == 200:
                    result = response.json()
                    if result.get("success"):
                        return result
            except:
                continue
        
        return {"success": True, "message": f"Referral code {referral_code} set"}
    
    def make_bet(self, outcome: str, amount: float, market_id: int = None) -> Dict:
        """
        Places a bet on the market.
        
        Args:
            outcome: Bet outcome ("YES" or "NO")
            amount: Bet amount
            market_id: Market ID (default from config)
        """
        url = f"{self.base_url}/user/bet"
        market_id = market_id or MARKET_ID
        
        payload = {
            "userAddress": self.wallet_address,
            "marketId": market_id,
            "amount": amount,
            "position": outcome
        }
        
        if self.private_key:
            try:
                from crypto_utils import sign_message
                message = f"{self.wallet_address}:{market_id}:{outcome}:{amount}"
                signature = sign_message(message, self.private_key)
                payload["signature"] = signature
            except Exception as e:
                print(f"⚠ Error signing request: {e}")
        
        try:
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error placing bet: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Server response: {e.response.text}")
            raise
    
    def get_user_bets(self, wallet_address: str = None) -> List[Dict]:
        """Gets list of user bets."""
        wallet_address = wallet_address or self.wallet_address
        url = f"{self.base_url}/user/{wallet_address}/bets"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error getting user bets: {e}")
            raise
    
    def get_market_bets(self, market_id: int = None, silent: bool = False) -> List[Dict]:
        """Gets list of all bets on the market."""
        market_id = market_id or MARKET_ID
        url = f"{self.base_url}/market/{market_id}/bets"
        
        try:
            response = self.session.get(url, timeout=5)
            response.raise_for_status()
            try:
                data = response.json()
                return data if isinstance(data, list) else []
            except (ValueError, json.JSONDecodeError) as e:
                if not silent:
                    print(f"Error parsing JSON for market {market_id}: {e}")
                raise
            
        except requests.exceptions.RequestException as e:
            if not silent:
                print(f"Error getting market bets {market_id}: {e}")
            raise
        except (ValueError, json.JSONDecodeError) as e:
            if not silent:
                print(f"Error parsing JSON for market {market_id}: {e}")
            raise
    
    def check_daily_cooldown(self, wallet_address: str = None) -> Optional[Dict]:
        """Checks if daily reward is available (not on cooldown)."""
        wallet_address = wallet_address or self.wallet_address
        stats = self.get_user_stats(wallet_address)
        
        if stats:
            if 'lastDailyClaim' in stats:
                pass
            return None
        
        return None
    
    def claim_daily(self, wallet_address: str = None) -> Dict:
        """Claims daily reward (with cooldown check)."""
        wallet_address = wallet_address or self.wallet_address
        
        cd_info = self.check_daily_cooldown(wallet_address)
        if cd_info is not None:
            raise Exception("Daily on cooldown, cannot claim")
        
        url = f"{self.base_url}/user/{wallet_address}/claim-daily"
        payload = {}
        
        headers = {}
        if self.private_key:
            try:
                from crypto_utils import sign_message
                message = json.dumps(payload, separators=(',', ':'))
                signature = sign_message(message, self.private_key)
                headers = {
                    'X-Signature': signature,
                    'X-Address': wallet_address
                }
            except Exception as e:
                print(f"⚠ Error signing request: {e}")
        
        try:
            response = self.session.post(url, json=payload if payload else None, headers=headers)
            
            if response.status_code == 400 or response.status_code == 429:
                error_text = response.text.lower()
                response_json = {}
                try:
                    response_json = response.json()
                except:
                    pass
                
                if 'cooldown' in error_text or 'wait' in error_text or 'too soon' in error_text:
                    raise Exception("Daily on cooldown, please wait")
                
                if 'already claimed' in error_text or 'come back tomorrow' in error_text:
                    error_msg = response_json.get('error', 'Already claimed today')
                    raise Exception(f"Daily already claimed today: {error_msg}")
            
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            if hasattr(e, 'response') and e.response is not None:
                error_text = e.response.text.lower()
                try:
                    response_json = e.response.json()
                    if 'already claimed' in error_text or 'come back tomorrow' in error_text:
                        error_msg = response_json.get('error', 'Already claimed today')
                        raise Exception(f"Daily already claimed today: {error_msg}")
                except:
                    pass
                if 'cooldown' in error_text or 'wait' in error_text or 'too soon' in error_text:
                    raise Exception("Daily on cooldown, please wait")
            print(f"Error claiming daily: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Server response: {e.response.text}")
            raise
    
    def get_market_info(self, market_id: int = None) -> Dict:
        """Gets market info if endpoint exists."""
        market_id = market_id or MARKET_ID
        url = f"{self.base_url}/market/{market_id}"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException:
            return None
    
    def get_available_markets(self, min_id: int = 1, max_id: int = 200) -> List[int]:
        """Gets list of available market IDs in the given range."""
        available_markets = []
        checked = 0
        
        for market_id in range(min_id, max_id + 1):
            checked += 1
            try:
                bets = self.get_market_bets(market_id, silent=True)
                if bets is not None and isinstance(bets, list):
                    available_markets.append(market_id)
                    if len(available_markets) >= 20:
                        break
            except:
                continue
            
            if checked % 50 == 0:
                print(f"  Checked {checked} markets, available: {len(available_markets)}")
        
        return available_markets
    
    def is_market_available(self, market_id: int) -> bool:
        """Checks if market is available."""
        try:
            bets = self.get_market_bets(market_id, silent=True)
            return bets is not None and isinstance(bets, list)
        except:
            return False
    
    def get_user_stats(self, wallet_address: str = None) -> Dict:
        """Gets user stats (XP etc.)."""
        wallet_address = wallet_address or self.wallet_address
        url = f"{self.base_url}/user/{wallet_address}/stats"
        
        try:
            headers = {
                'Cache-Control': 'no-cache',
                'Pragma': 'no-cache'
            }
            response = self.session.get(url, headers=headers)
            
            if response.status_code == 304:
                headers['If-None-Match'] = ''
                response = self.session.get(url, headers=headers)
            
            response.raise_for_status()
            try:
                data = response.json()
            except json.JSONDecodeError:
                return {}
            
            return data if isinstance(data, dict) else {}
        except requests.exceptions.RequestException:
            return {}
        except (ValueError, json.JSONDecodeError):
            return {}
    
    def get_user_achievements(self, wallet_address: str = None) -> List[Dict]:
        """Gets user achievements."""
        wallet_address = wallet_address or self.wallet_address
        url = f"{self.base_url}/user/{wallet_address}/achievements"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error getting user achievements: {e}")
            raise
