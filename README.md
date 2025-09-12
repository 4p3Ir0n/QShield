# QShield: Quantum-Resistant Real-Time Intrusion Detection and Response System

## Overview

QShield is the world's first open-source, quantum-inspired cybersecurity framework that combines quantum entropy, quantum machine learning, and post-quantum cryptography to detect and respond to quantum-enabled cyber threats in real time.

## Features

- **Quantum-Safe Cryptography SDK**: Comprehensive post-quantum cryptographic algorithms
- Quantum entropy key/session token generation
- Quantum-inspired anomaly detection
- Automated quantum-aware incident response
- Quantum attack simulation (Shor's, Grover's)
- Adaptive post-quantum cryptography integration
- Real-time dashboard & API

## Quantum-Safe Cryptography SDK

### Supported Algorithm Families

1. **Lattice-based Cryptography**
   - Kyber KEM (Key Encapsulation Mechanism)
   - Dilithium Digital Signatures

2. **Hash-based Cryptography**
   - SPHINCS+ Digital Signatures

3. **Code-based Cryptography**
   - McEliece KEM

### SDK Usage

#### Basic SDK Initialization

```python
from pqcrypto_integration.pqcrypto_wrapper import PQCryptoSDK

# Initialize the SDK
sdk = PQCryptoSDK()

# List available algorithms
algorithms = sdk.list_algorithms()
print("Available algorithms:", list(algorithms.keys()))
```

#### Key Generation

```python
# Generate a key pair for Kyber768 KEM
keys = sdk.generate_keypair('kyber768')
public_key = keys['public_key']
private_key = keys['private_key']

# Generate keys for digital signatures
sig_keys = sdk.generate_keypair('sphincs')
```

#### Key Encapsulation Mechanism (KEM)

```python
# Encapsulate a shared secret
ciphertext, shared_secret = sdk.encapsulate_secret('kyber768', public_key)

# Decapsulate the shared secret
recovered_secret = sdk.decapsulate_secret('kyber768', private_key, ciphertext)
```

#### Digital Signatures

```python
# Sign a message
message = b"Hello, quantum-safe world!"
signature = sdk.sign_message('sphincs', sig_keys['private_key'], message)

# Verify signature
is_valid = sdk.verify_signature('sphincs', sig_keys['public_key'], message, signature)
```

### API Endpoints

The SDK is integrated with QShield's REST API:

#### Algorithm Management
- `GET /pqcrypto/algorithms` - List all available algorithms
- `GET /pqcrypto/info` - Get SDK information

#### Key Operations
- `POST /pqcrypto/keygen` - Generate key pairs
- `POST /pqcrypto/encapsulate` - Encapsulate shared secrets
- `POST /pqcrypto/decapsulate` - Decapsulate shared secrets

#### Digital Signatures
- `POST /pqcrypto/sign` - Sign messages
- `POST /pqcrypto/verify` - Verify signatures

### Extensibility

The SDK is designed for extensibility:

```python
# Add custom algorithms
from pqcrypto_integration.algorithms.base import KEMAlgorithm

class CustomKEM(KEMAlgorithm):
    # Implement required methods
    pass

# Add to SDK
sdk.add_algorithm('custom_kem', CustomKEM())
```

## Getting Started

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Run the API: `uvicorn api.main:app --reload`
4. Explore the dashboard: `streamlit run dashboard/app.py`

### Example Usage

```python
from pqcrypto_integration.pqcrypto_wrapper import PQCryptoSDK

# Initialize SDK
sdk = PQCryptoSDK()

# Generate quantum-safe keys
keys = sdk.generate_keypair('kyber768')

# Secure key exchange
ciphertext, secret = sdk.encapsulate_secret('kyber768', keys['public_key'])
recovered = sdk.decapsulate_secret('kyber768', keys['private_key'], ciphertext)

print(f"Key exchange successful: {secret == recovered}")

# Digital signatures for authentication
sig_keys = sdk.generate_keypair('sphincs')
message = b"Quantum-safe message"
signature = sdk.sign_message('sphincs', sig_keys['private_key'], message)
verified = sdk.verify_signature('sphincs', sig_keys['public_key'], message, signature)

print(f"Signature verified: {verified}")
```

## Security Features

### Post-Quantum Algorithms

- **NIST-approved algorithms** (when available)
- **Quantum-resistant** against Shor's and Grover's algorithms
- **Future-proof** cryptographic primitives
- **Modular design** for easy algorithm updates

### Integration Features

- **Hybrid cryptography** combining classical and post-quantum
- **Seamless key management** across algorithm types
- **API-first design** for easy integration
- **Extensible architecture** for new algorithms

## Algorithm Information

Each algorithm provides detailed metadata:

```python
info = sdk.list_algorithms()
kyber_info = info['kyber768']
print(f"Family: {kyber_info['family']}")
print(f"Type: {kyber_info['type']}")
print(f"Key size: {kyber_info['key_size']} bytes")
```

## Performance Considerations

- **Lattice-based**: Fast operations, moderate key sizes
- **Hash-based**: Large signatures, high security
- **Code-based**: Large keys, proven security

Choose algorithms based on your specific requirements for security level, performance, and resource constraints.

## License

MIT
