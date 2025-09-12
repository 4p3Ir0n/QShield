from fastapi import APIRouter, Request, HTTPException, Depends
from quantum_entropy.entropy_manager import EntropyManager
from pqcrypto_integration.pqcrypto_wrapper import PQCryptoSDK
from .schemas import (
    KeyGenerationRequest, KeyGenerationResponse,
    EncapsulationRequest, EncapsulationResponse,
    DecapsulationRequest, DecapsulationResponse, 
    SigningRequest, SigningResponse,
    VerificationRequest, VerificationResponse,
    AlgorithmListResponse, SDKInfoResponse
)
import numpy as np
import os

API_KEY = os.environ.get("QSHIELD_API_KEY", "dev-secret")  # Set this in your environment for production

router = APIRouter()
manager = EntropyManager()
pq_sdk = PQCryptoSDK()  # Initialize PQ Crypto SDK

def check_api_key(request: Request):
    key = request.headers.get("x-api-key")
    if key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key.")

@router.get("/entropy")
def get_entropy(n: int = 32, request: Request = None):
    check_api_key(request)
    value, source = manager.get_entropy(n)
    return {"entropy": value.hex(), "source": source}

@router.get("/detect")
def detect_anomaly(n: int = 32, threshold: float = 0.2, request: Request = None):
    check_api_key(request)
    value, source = manager.get_entropy(n)
    arr = np.frombuffer(value, dtype=np.uint8) / 255.0
    mean = arr.mean()
    anomaly = mean < threshold or mean > (1 - threshold)
    return {
        "anomaly_detected": anomaly,
        "anomaly_score": float(mean),
        "entropy": value.hex(),
        "source": source,
        "threshold": threshold
    }

@router.get("/simulate_attack")
def simulate_attack(strength: float = 0.5, request: Request = None):
    check_api_key(request)
    # Simulate: higher strength => higher success chance
    import random
    success = random.random() < strength
    desc = "Quantum attack succeeded" if success else "Quantum attack failed"
    return {
        "attack_success": success,
        "description": desc,
        "strength": strength
    }

# Post-Quantum Cryptography SDK Endpoints

@router.get("/pqcrypto/algorithms", response_model=AlgorithmListResponse)
def list_pq_algorithms(request: Request = None):
    """List all available post-quantum cryptographic algorithms."""
    check_api_key(request)
    try:
        algorithms = pq_sdk.list_algorithms()
        return AlgorithmListResponse(
            algorithms=algorithms,
            total_count=len(algorithms)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/pqcrypto/info", response_model=SDKInfoResponse)
def get_sdk_info(request: Request = None):
    """Get comprehensive information about the PQ Crypto SDK."""
    check_api_key(request)
    try:
        sdk_info = pq_sdk.get_sdk_info()
        return SDKInfoResponse(sdk_info=sdk_info)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/pqcrypto/keygen", response_model=KeyGenerationResponse)
def generate_keypair(request_data: KeyGenerationRequest, request: Request = None):
    """Generate a new key pair for the specified algorithm."""
    check_api_key(request)
    try:
        keys = pq_sdk.generate_keypair(request_data.algorithm)
        algorithm_info = pq_sdk.list_algorithms()[request_data.algorithm]
        
        return KeyGenerationResponse(
            algorithm=request_data.algorithm,
            public_key=keys['public_key'].hex(),
            private_key=keys['private_key'].hex(),
            key_info=algorithm_info
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/pqcrypto/encapsulate", response_model=EncapsulationResponse)
def encapsulate_secret(request_data: EncapsulationRequest, request: Request = None):
    """Encapsulate a shared secret using a KEM algorithm."""
    check_api_key(request)
    try:
        public_key = bytes.fromhex(request_data.public_key)
        ciphertext, shared_secret = pq_sdk.encapsulate_secret(request_data.algorithm, public_key)
        
        return EncapsulationResponse(
            algorithm=request_data.algorithm,
            ciphertext=ciphertext.hex(),
            shared_secret=shared_secret.hex()
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/pqcrypto/decapsulate", response_model=DecapsulationResponse)
def decapsulate_secret(request_data: DecapsulationRequest, request: Request = None):
    """Decapsulate a shared secret using a KEM algorithm."""
    check_api_key(request)
    try:
        private_key = bytes.fromhex(request_data.private_key)
        ciphertext = bytes.fromhex(request_data.ciphertext)
        shared_secret = pq_sdk.decapsulate_secret(request_data.algorithm, private_key, ciphertext)
        
        return DecapsulationResponse(
            algorithm=request_data.algorithm,
            shared_secret=shared_secret.hex()
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/pqcrypto/sign", response_model=SigningResponse)
def sign_message(request_data: SigningRequest, request: Request = None):
    """Sign a message using a digital signature algorithm."""
    check_api_key(request)
    try:
        private_key = bytes.fromhex(request_data.private_key)
        message = bytes.fromhex(request_data.message)
        signature = pq_sdk.sign_message(request_data.algorithm, private_key, message)
        
        return SigningResponse(
            algorithm=request_data.algorithm,
            signature=signature.hex(),
            message=request_data.message
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/pqcrypto/verify", response_model=VerificationResponse)
def verify_signature(request_data: VerificationRequest, request: Request = None):
    """Verify a digital signature."""
    check_api_key(request)
    try:
        public_key = bytes.fromhex(request_data.public_key)
        message = bytes.fromhex(request_data.message)
        signature = bytes.fromhex(request_data.signature)
        
        is_valid = pq_sdk.verify_signature(request_data.algorithm, public_key, message, signature)
        
        return VerificationResponse(
            algorithm=request_data.algorithm,
            is_valid=is_valid,
            message=request_data.message
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/healthz")
def health():
    return {"status": "ok"}
