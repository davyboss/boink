"""
Utilities for cryptography and transaction signing
"""
from eth_account import Account
from eth_account.messages import encode_defunct
from typing import Optional
import hashlib


def sign_message(message: str, private_key: str) -> str:
    """
    Signs a message with private key (EIP-191).
    
    Args:
        message: Message to sign
        private_key: Private key (with or without 0x prefix)
    
    Returns:
        Signature in hex format
    """
    if private_key.startswith('0x'):
        private_key = private_key[2:]
    
    account = Account.from_key(private_key)
    message_encoded = encode_defunct(text=message)
    signed_message = account.sign_message(message_encoded)
    
    return signed_message.signature.hex()


def verify_address_from_key(private_key: str) -> str:
    """
    Derives wallet address from private key.
    
    Args:
        private_key: Private key (with or without 0x prefix)
    
    Returns:
        Wallet address
    """
    if private_key.startswith('0x'):
        private_key = private_key[2:]
    
    account = Account.from_key(private_key)
    return account.address


def verify_key_address_match(private_key: str, address: str) -> bool:
    """
    Checks if private key matches the given wallet address.
    
    Args:
        private_key: Private key
        address: Wallet address
    
    Returns:
        True if key matches address, False otherwise
    """
    try:
        derived_address = verify_address_from_key(private_key)
        return derived_address.lower() == address.lower()
    except Exception:
        return False
