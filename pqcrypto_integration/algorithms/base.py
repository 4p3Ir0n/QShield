"""
Base classes for post-quantum cryptographic algorithms.

This module defines abstract base classes that provide a consistent interface
for different types of cryptographic algorithms.
"""

from abc import ABC, abstractmethod
from typing import Tuple, Union, Any
import secrets


class CryptoAlgorithm(ABC):
    """Base class for all cryptographic algorithms."""
    
    def __init__(self, algorithm_name: str):
        self.algorithm_name = algorithm_name
        self.key_pair = None
    
    @abstractmethod
    def generate_keys(self) -> Tuple[bytes, bytes]:
        """Generate a new key pair.
        
        Returns:
            Tuple of (public_key, private_key) as bytes
        """
        pass
    
    @abstractmethod
    def get_algorithm_info(self) -> dict:
        """Get information about the algorithm.
        
        Returns:
            Dictionary with algorithm metadata
        """
        pass


class KEMAlgorithm(CryptoAlgorithm):
    """Key Encapsulation Mechanism algorithm interface."""
    
    @abstractmethod
    def encapsulate(self, public_key: bytes) -> Tuple[bytes, bytes]:
        """Encapsulate a shared secret.
        
        Args:
            public_key: Public key for encapsulation
            
        Returns:
            Tuple of (ciphertext, shared_secret)
        """
        pass
    
    @abstractmethod
    def decapsulate(self, private_key: bytes, ciphertext: bytes) -> bytes:
        """Decapsulate the shared secret.
        
        Args:
            private_key: Private key for decapsulation
            ciphertext: Ciphertext containing encapsulated secret
            
        Returns:
            The shared secret
        """
        pass


class SignatureAlgorithm(CryptoAlgorithm):
    """Digital signature algorithm interface."""
    
    @abstractmethod
    def sign(self, private_key: bytes, message: bytes) -> bytes:
        """Sign a message.
        
        Args:
            private_key: Private key for signing
            message: Message to sign
            
        Returns:
            Digital signature
        """
        pass
    
    @abstractmethod
    def verify(self, public_key: bytes, message: bytes, signature: bytes) -> bool:
        """Verify a signature.
        
        Args:
            public_key: Public key for verification
            message: Original message
            signature: Digital signature to verify
            
        Returns:
            True if signature is valid, False otherwise
        """
        pass


class EncryptionAlgorithm(CryptoAlgorithm):
    """Public key encryption algorithm interface."""
    
    @abstractmethod
    def encrypt(self, public_key: bytes, plaintext: bytes) -> bytes:
        """Encrypt data.
        
        Args:
            public_key: Public key for encryption
            plaintext: Data to encrypt
            
        Returns:
            Encrypted data
        """
        pass
    
    @abstractmethod
    def decrypt(self, private_key: bytes, ciphertext: bytes) -> bytes:
        """Decrypt data.
        
        Args:
            private_key: Private key for decryption
            ciphertext: Data to decrypt
            
        Returns:
            Decrypted data
        """
        pass