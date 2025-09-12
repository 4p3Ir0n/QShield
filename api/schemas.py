from pydantic import BaseModel
from typing import Optional, Dict, Any

class EntropyRequest(BaseModel):
    n: int = 32

# Post-Quantum Cryptography SDK Schemas

class KeyGenerationRequest(BaseModel):
    algorithm: str
    
class KeyGenerationResponse(BaseModel):
    algorithm: str
    public_key: str  # hex encoded
    private_key: str  # hex encoded
    key_info: Dict[str, Any]

class EncapsulationRequest(BaseModel):
    algorithm: str
    public_key: str  # hex encoded

class EncapsulationResponse(BaseModel):
    algorithm: str
    ciphertext: str  # hex encoded
    shared_secret: str  # hex encoded

class DecapsulationRequest(BaseModel):
    algorithm: str
    private_key: str  # hex encoded
    ciphertext: str  # hex encoded

class DecapsulationResponse(BaseModel):
    algorithm: str
    shared_secret: str  # hex encoded

class SigningRequest(BaseModel):
    algorithm: str
    private_key: str  # hex encoded
    message: str  # hex encoded message

class SigningResponse(BaseModel):
    algorithm: str
    signature: str  # hex encoded
    message: str  # hex encoded

class VerificationRequest(BaseModel):
    algorithm: str
    public_key: str  # hex encoded
    message: str  # hex encoded
    signature: str  # hex encoded

class VerificationResponse(BaseModel):
    algorithm: str
    is_valid: bool
    message: str  # hex encoded

class AlgorithmListResponse(BaseModel):
    algorithms: Dict[str, Dict[str, Any]]
    total_count: int

class SDKInfoResponse(BaseModel):
    sdk_info: Dict[str, Any]
