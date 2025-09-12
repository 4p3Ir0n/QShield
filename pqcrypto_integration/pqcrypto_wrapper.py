"""
Quantum-Safe Cryptography SDK

This module provides a comprehensive SDK for post-quantum cryptographic algorithms
including lattice-based, hash-based, and code-based cryptography.
"""

from typing import Dict, Tuple, Union, Optional, Any
import json
from .algorithms import (
    KyberKEM, DilithiumSignature, SphincsSignature, 
    McElieceKEM, CryptoAlgorithm
)


class PQCryptoSDK:
    """
    Quantum-Safe Cryptography SDK
    
    A comprehensive SDK providing post-quantum cryptographic algorithms including:
    - Lattice-based: Kyber KEM, Dilithium signatures
    - Hash-based: SPHINCS+ signatures  
    - Code-based: McEliece KEM
    
    Features:
    - Modular algorithm support
    - Extensible architecture for new algorithms
    - Consistent API across all algorithm types
    - Key generation, encryption, decryption, and digital signatures
    """
    
    def __init__(self):
        """Initialize the SDK with available algorithms."""
        self.algorithms = {
            # Key Encapsulation Mechanisms
            'kyber768': KyberKEM(768),
            'kyber512': KyberKEM(512),
            'mceliece': McElieceKEM(),
            
            # Digital Signatures
            'dilithium3': DilithiumSignature(3),
            'dilithium2': DilithiumSignature(2), 
            'sphincs': SphincsSignature("128s"),
        }
        
        self.keys = {}  # Store generated key pairs
    
    def list_algorithms(self) -> Dict[str, Dict]:
        """
        List all available algorithms with their information.
        
        Returns:
            Dictionary mapping algorithm names to their info
        """
        return {
            name: alg.get_algorithm_info() 
            for name, alg in self.algorithms.items()
        }
    
    def generate_keypair(self, algorithm: str) -> Dict[str, bytes]:
        """
        Generate a new key pair for the specified algorithm.
        
        Args:
            algorithm: Name of the algorithm (e.g., 'kyber768', 'dilithium3')
            
        Returns:
            Dictionary with 'public_key' and 'private_key' as bytes
            
        Raises:
            ValueError: If algorithm is not supported
        """
        if algorithm not in self.algorithms:
            raise ValueError(f"Algorithm '{algorithm}' not supported. Available: {list(self.algorithms.keys())}")
        
        alg = self.algorithms[algorithm]
        public_key, private_key = alg.generate_keys()
        
        # Store key pair
        self.keys[algorithm] = {
            'public_key': public_key,
            'private_key': private_key
        }
        
        return self.keys[algorithm].copy()
    
    def get_keys(self, algorithm: str) -> Optional[Dict[str, bytes]]:
        """
        Get stored key pair for an algorithm.
        
        Args:
            algorithm: Name of the algorithm
            
        Returns:
            Dictionary with keys or None if not found
        """
        return self.keys.get(algorithm, {}).copy() if algorithm in self.keys else None
    
    def encapsulate_secret(self, algorithm: str, public_key: bytes) -> Tuple[bytes, bytes]:
        """
        Encapsulate a shared secret using a KEM algorithm.
        
        Args:
            algorithm: Name of KEM algorithm
            public_key: Public key for encapsulation
            
        Returns:
            Tuple of (ciphertext, shared_secret)
            
        Raises:
            ValueError: If algorithm doesn't support KEM operations
        """
        if algorithm not in self.algorithms:
            raise ValueError(f"Algorithm '{algorithm}' not supported")
        
        alg = self.algorithms[algorithm]
        if not hasattr(alg, 'encapsulate'):
            raise ValueError(f"Algorithm '{algorithm}' does not support encapsulation")
        
        return alg.encapsulate(public_key)
    
    def decapsulate_secret(self, algorithm: str, private_key: bytes, ciphertext: bytes) -> bytes:
        """
        Decapsulate a shared secret using a KEM algorithm.
        
        Args:
            algorithm: Name of KEM algorithm
            private_key: Private key for decapsulation
            ciphertext: Ciphertext containing encapsulated secret
            
        Returns:
            The shared secret
            
        Raises:
            ValueError: If algorithm doesn't support KEM operations
        """
        if algorithm not in self.algorithms:
            raise ValueError(f"Algorithm '{algorithm}' not supported")
        
        alg = self.algorithms[algorithm]
        if not hasattr(alg, 'decapsulate'):
            raise ValueError(f"Algorithm '{algorithm}' does not support decapsulation")
        
        return alg.decapsulate(private_key, ciphertext)
    
    def sign_message(self, algorithm: str, private_key: bytes, message: bytes) -> bytes:
        """
        Sign a message using a digital signature algorithm.
        
        Args:
            algorithm: Name of signature algorithm
            private_key: Private key for signing
            message: Message to sign
            
        Returns:
            Digital signature
            
        Raises:
            ValueError: If algorithm doesn't support signatures
        """
        if algorithm not in self.algorithms:
            raise ValueError(f"Algorithm '{algorithm}' not supported")
        
        alg = self.algorithms[algorithm]
        if not hasattr(alg, 'sign'):
            raise ValueError(f"Algorithm '{algorithm}' does not support signing")
        
        return alg.sign(private_key, message)
    
    def verify_signature(self, algorithm: str, public_key: bytes, 
                        message: bytes, signature: bytes) -> bool:
        """
        Verify a digital signature.
        
        Args:
            algorithm: Name of signature algorithm
            public_key: Public key for verification
            message: Original message
            signature: Digital signature to verify
            
        Returns:
            True if signature is valid, False otherwise
            
        Raises:
            ValueError: If algorithm doesn't support signatures
        """
        if algorithm not in self.algorithms:
            raise ValueError(f"Algorithm '{algorithm}' not supported")
        
        alg = self.algorithms[algorithm]
        if not hasattr(alg, 'verify'):
            raise ValueError(f"Algorithm '{algorithm}' does not support signature verification")
        
        return alg.verify(public_key, message, signature)
    
    def encrypt_data(self, algorithm: str, public_key: bytes, plaintext: bytes) -> bytes:
        """
        Encrypt data using a public key encryption algorithm.
        
        Args:
            algorithm: Name of encryption algorithm
            public_key: Public key for encryption
            plaintext: Data to encrypt
            
        Returns:
            Encrypted data
            
        Raises:
            ValueError: If algorithm doesn't support encryption
        """
        if algorithm not in self.algorithms:
            raise ValueError(f"Algorithm '{algorithm}' not supported")
        
        alg = self.algorithms[algorithm]
        if not hasattr(alg, 'encrypt'):
            raise ValueError(f"Algorithm '{algorithm}' does not support encryption")
        
        return alg.encrypt(public_key, plaintext)
    
    def decrypt_data(self, algorithm: str, private_key: bytes, ciphertext: bytes) -> bytes:
        """
        Decrypt data using a private key.
        
        Args:
            algorithm: Name of encryption algorithm  
            private_key: Private key for decryption
            ciphertext: Data to decrypt
            
        Returns:
            Decrypted data
            
        Raises:
            ValueError: If algorithm doesn't support encryption
        """
        if algorithm not in self.algorithms:
            raise ValueError(f"Algorithm '{algorithm}' not supported")
        
        alg = self.algorithms[algorithm]
        if not hasattr(alg, 'decrypt'):
            raise ValueError(f"Algorithm '{algorithm}' does not support decryption")
        
        return alg.decrypt(private_key, ciphertext)
    
    def add_algorithm(self, name: str, algorithm: CryptoAlgorithm):
        """
        Add a new algorithm to the SDK (extensibility feature).
        
        Args:
            name: Name for the algorithm
            algorithm: Algorithm instance implementing CryptoAlgorithm interface
        """
        self.algorithms[name] = algorithm
    
    def remove_algorithm(self, name: str):
        """
        Remove an algorithm from the SDK.
        
        Args:
            name: Name of algorithm to remove
        """
        if name in self.algorithms:
            del self.algorithms[name]
        if name in self.keys:
            del self.keys[name]
    
    def export_public_key(self, algorithm: str, format: str = 'hex') -> str:
        """
        Export public key in specified format.
        
        Args:
            algorithm: Algorithm name
            format: Export format ('hex', 'base64')
            
        Returns:
            Formatted public key string
        """
        if algorithm not in self.keys:
            raise ValueError(f"No keys found for algorithm '{algorithm}'")
        
        public_key = self.keys[algorithm]['public_key']
        
        if format == 'hex':
            return public_key.hex()
        elif format == 'base64':
            import base64
            return base64.b64encode(public_key).decode('ascii')
        else:
            raise ValueError(f"Unsupported format '{format}'. Use 'hex' or 'base64'")
    
    def get_sdk_info(self) -> Dict[str, Any]:
        """
        Get comprehensive SDK information.
        
        Returns:
            Dictionary with SDK metadata and algorithm info
        """
        return {
            "name": "QShield Quantum-Safe Cryptography SDK",
            "version": "1.0.0",
            "description": "Post-quantum cryptographic algorithms for quantum-resistant security",
            "supported_families": ["Lattice-based", "Hash-based", "Code-based"],
            "algorithms": self.list_algorithms(),
            "total_algorithms": len(self.algorithms),
            "extensible": True
        }


# Maintain backward compatibility
class PQCryptoWrapper(PQCryptoSDK):
    """Legacy wrapper class for backward compatibility."""
    
    def __init__(self):
        super().__init__()
    
    def encrypt(self, data: bytes, key: bytes) -> bytes:
        """Legacy encrypt method - uses Kyber KEM by default."""
        # For backward compatibility, use KEM approach
        ciphertext, shared_secret = self.encapsulate_secret('kyber768', key)
        
        # Use shared secret to encrypt data (simplified)
        import hashlib
        hasher = hashlib.sha256()
        hasher.update(shared_secret)
        keystream = hasher.digest()
        
        while len(keystream) < len(data):
            hasher = hashlib.sha256()
            hasher.update(keystream)
            keystream += hasher.digest()
        
        encrypted = bytes(a ^ b for a, b in zip(data, keystream[:len(data)]))
        return ciphertext + encrypted
    
    def decrypt(self, data: bytes, key: bytes) -> bytes:
        """Legacy decrypt method - uses Kyber KEM by default."""
        # Split ciphertext and encrypted data
        if len(data) < 48:  # Minimum KEM ciphertext size
            raise ValueError("Invalid encrypted data")
        
        kem_ciphertext = data[:48]
        encrypted_data = data[48:]
        
        # Recover shared secret
        shared_secret = self.decapsulate_secret('kyber768', key, kem_ciphertext)
        
        # Decrypt data
        import hashlib
        hasher = hashlib.sha256()
        hasher.update(shared_secret)
        keystream = hasher.digest()
        
        while len(keystream) < len(encrypted_data):
            hasher = hashlib.sha256()
            hasher.update(keystream)
            keystream += hasher.digest()
        
        return bytes(a ^ b for a, b in zip(encrypted_data, keystream[:len(encrypted_data)]))
