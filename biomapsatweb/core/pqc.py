"""biomapsatweb-pki — interface PQC (ML-KEM/ML-DSA) com modo de referência stdlib.

Produção: biblioteca PQC auditada (liboqs ou equivalente) compilada e espelhada
em registro nacional. Este módulo de referência usa HMAC-SHA256/SHA-256 para que
o framework rode sem dependências externas; a interface é idêntica à produção.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets

ALGORITHMS = {
    "kem": "ML-KEM-768 (referência: HMAC-SHA256)",
    "sig": "ML-DSA-65 (referência: HMAC-SHA256)",
}


def key_exchange_keypair() -> tuple[bytes, bytes]:
    """Modo referência: (privado, público) simétrico de 32 bytes.
    Produção: ML-KEM-768 encapsulation key + decapsulation key."""
    priv = secrets.token_bytes(32)
    pub = hashlib.sha256(b"pub" + priv).digest()
    return priv, pub


def key_exchange_shared_secret(private_key: bytes, peer_public: bytes) -> bytes:
    """Modo referência: derivar segredo compartilhado (produção: ML-KEM decapsulate)."""
    return hashlib.sha256(b"kem" + private_key + peer_public).digest()


def sign(message: bytes, private_key: bytes) -> bytes:
    """Produção: ML-DSA-65. Referência: HMAC-SHA256."""
    return hmac.new(private_key, message, hashlib.sha256).digest()


def verify(message: bytes, signature: bytes, public_key: bytes) -> bool:
    """Modo referência: re-deriva o HMAC a partir da chave pública espelhada."""
    expected = hmac.new(public_key, message, hashlib.sha256).digest()
    return hmac.compare_digest(expected, signature)


def derive_session_key(shared_secret: bytes, context: bytes = b"biomapsatweb") -> bytes:
    return hashlib.sha256(b"session" + context + shared_secret).digest()
