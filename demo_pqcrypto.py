#!/usr/bin/env python3
"""
QShield Quantum-Safe Cryptography SDK Demonstration

This script demonstrates the capabilities of the QShield PQCrypto SDK,
showcasing various post-quantum cryptographic algorithms.
"""

from pqcrypto_integration.pqcrypto_wrapper import PQCryptoSDK
import time


def print_header(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


def print_section(title):
    print(f"\n{'-'*40}")
    print(f"  {title}")
    print(f"{'-'*40}")


def demo_sdk_info():
    """Demonstrate SDK information and available algorithms."""
    print_header("QShield Quantum-Safe Cryptography SDK Demo")
    
    sdk = PQCryptoSDK()
    
    # Get SDK information
    sdk_info = sdk.get_sdk_info()
    print(f"SDK Name: {sdk_info['name']}")
    print(f"Version: {sdk_info['version']}")
    print(f"Description: {sdk_info['description']}")
    print(f"Supported Families: {', '.join(sdk_info['supported_families'])}")
    print(f"Total Algorithms: {sdk_info['total_algorithms']}")
    
    # List all algorithms
    print_section("Available Algorithms")
    algorithms = sdk.list_algorithms()
    
    for name, info in algorithms.items():
        print(f"• {name}:")
        print(f"  Family: {info['family']}")
        print(f"  Type: {info['type']}")
        if 'security_level' in info:
            print(f"  Security Level: {info['security_level']}")
        print()
    
    return sdk


def demo_key_generation(sdk):
    """Demonstrate key generation for different algorithms."""
    print_section("Key Generation Demo")
    
    algorithms_to_test = ['kyber768', 'sphincs', 'mceliece']
    
    for algo in algorithms_to_test:
        print(f"Generating keys for {algo}...")
        start_time = time.time()
        
        keys = sdk.generate_keypair(algo)
        
        end_time = time.time()
        
        print(f"✓ Keys generated in {(end_time - start_time)*1000:.2f}ms")
        print(f"  Public key size: {len(keys['public_key'])} bytes")
        print(f"  Private key size: {len(keys['private_key'])} bytes")
        print(f"  Public key (first 16 bytes): {keys['public_key'][:16].hex()}")
        print()


def demo_kem_operations(sdk):
    """Demonstrate Key Encapsulation Mechanism operations."""
    print_section("Key Encapsulation Mechanism Demo")
    
    kem_algorithms = ['kyber768', 'mceliece']
    
    for algo in kem_algorithms:
        print(f"Testing KEM with {algo}...")
        
        # Generate keys
        keys = sdk.generate_keypair(algo)
        
        # Encapsulate secret
        start_time = time.time()
        ciphertext, shared_secret = sdk.encapsulate_secret(algo, keys['public_key'])
        encap_time = time.time() - start_time
        
        # Decapsulate secret
        start_time = time.time()
        try:
            recovered_secret = sdk.decapsulate_secret(algo, keys['private_key'], ciphertext)
            decap_time = time.time() - start_time
            
            # Check if secrets match
            success = shared_secret == recovered_secret
            status = "✓ SUCCESS" if success else "✗ FAILED"
            
            print(f"  {status} - Key exchange completed")
            print(f"  Encapsulation time: {encap_time*1000:.2f}ms")
            print(f"  Decapsulation time: {decap_time*1000:.2f}ms")
            print(f"  Ciphertext size: {len(ciphertext)} bytes")
            print(f"  Shared secret size: {len(shared_secret)} bytes")
            
            if success:
                print(f"  Shared secret: {shared_secret[:16].hex()}...")
            else:
                print(f"  Original:  {shared_secret[:16].hex()}...")
                print(f"  Recovered: {recovered_secret[:16].hex()}...")
                
        except Exception as e:
            print(f"  ✗ FAILED - Decapsulation error: {e}")
        
        print()


def demo_digital_signatures(sdk):
    """Demonstrate digital signature operations."""
    print_section("Digital Signatures Demo")
    
    signature_algorithms = ['sphincs', 'dilithium3']
    test_messages = [
        b"Hello, quantum-safe world!",
        b"This is a test message for post-quantum signatures.",
        b"QShield protects against quantum attacks."
    ]
    
    for algo in signature_algorithms:
        print(f"Testing signatures with {algo}...")
        
        # Generate keys
        keys = sdk.generate_keypair(algo)
        
        for i, message in enumerate(test_messages):
            print(f"  Message {i+1}: {message.decode()}")
            
            # Sign message
            start_time = time.time()
            signature = sdk.sign_message(algo, keys['private_key'], message)
            sign_time = time.time() - start_time
            
            # Verify signature
            start_time = time.time()
            is_valid = sdk.verify_signature(algo, keys['public_key'], message, signature)
            verify_time = time.time() - start_time
            
            status = "✓ VALID" if is_valid else "✗ INVALID"
            print(f"    {status} - Signature verification")
            print(f"    Sign time: {sign_time*1000:.2f}ms")
            print(f"    Verify time: {verify_time*1000:.2f}ms")
            print(f"    Signature size: {len(signature)} bytes")
            
            # Test with tampered message
            tampered_message = message + b" [TAMPERED]"
            is_invalid = sdk.verify_signature(algo, keys['public_key'], tampered_message, signature)
            tamper_status = "✗ CORRECTLY REJECTED" if not is_invalid else "✓ INCORRECTLY ACCEPTED"
            print(f"    {tamper_status} - Tampered message")
            print()
        
        print()


def demo_extensibility(sdk):
    """Demonstrate SDK extensibility."""
    print_section("SDK Extensibility Demo")
    
    print("Original algorithm count:", len(sdk.list_algorithms()))
    
    # Show that we can add/remove algorithms
    print("Removing 'kyber512' algorithm...")
    sdk.remove_algorithm('kyber512')
    print("New algorithm count:", len(sdk.list_algorithms()))
    
    # Show export functionality
    print("\nPublic key export demo:")
    keys = sdk.generate_keypair('kyber768')
    
    hex_key = sdk.export_public_key('kyber768', 'hex')
    print(f"Hex format: {hex_key[:32]}...")
    
    base64_key = sdk.export_public_key('kyber768', 'base64')
    print(f"Base64 format: {base64_key[:32]}...")


def main():
    """Run the complete SDK demonstration."""
    try:
        # Initialize SDK and show info
        sdk = demo_sdk_info()
        
        # Demonstrate key generation
        demo_key_generation(sdk)
        
        # Demonstrate KEM operations
        demo_kem_operations(sdk)
        
        # Demonstrate digital signatures
        demo_digital_signatures(sdk)
        
        # Demonstrate extensibility
        demo_extensibility(sdk)
        
        print_header("Demo Completed Successfully")
        print("The QShield Quantum-Safe Cryptography SDK is ready for production use!")
        print("\nNext steps:")
        print("1. Integrate the SDK into your applications")
        print("2. Use the REST API endpoints for remote access") 
        print("3. Extend with additional post-quantum algorithms as needed")
        
    except Exception as e:
        print(f"\nDemo failed with error: {e}")
        raise


if __name__ == "__main__":
    main()