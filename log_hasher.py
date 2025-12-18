import hashlib
import json
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa,padding
from Blockchain_package.blockchain import Blockchain
import os

LOGFILE = "ssh_honeypot.log"
PRIVATE_KEY_FILE = "honeypot_private.pem"
PUBLIC_KEY_FILE = "honeypot_public.pem"

def generate_keys():
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )
    public_key = private_key.public_key()

    # save private key
    with open(PRIVATE_KEY_FILE, "wb") as f:
        f.write(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
        )

    # save public key
    with open(PUBLIC_KEY_FILE, "wb") as f:
        f.write(
            public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )

    print("[+] New RSA key pair generated.")


def load_private_key():
    """Loads private key or auto-generates it if missing."""
    if not os.path.exists(PRIVATE_KEY_FILE):
        print("[!] Private key missing — generating new one.")
        generate_keys()

    with open(PRIVATE_KEY_FILE, "rb") as f:
        private_key = serialization.load_pem_private_key(
            f.read(), password=None
        )
    return private_key


def hash_entire_log():
    with open(LOGFILE, "rb") as f:
        data = f.read()
        return hashlib.sha256(data).hexdigest()


def sign_log(hash_value):
    private_key = load_private_key()
    signature = private_key.sign(
        hash_value.encode(),
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256()
    )
    return signature.hex()


def store_in_blockchain(hash_value, signature):
    chain = Blockchain()
    entry = {
        "log_hash": hash_value,
        "signature": signature,
        "file": LOGFILE,
    }
    chain.add_transaction(entry)
    block = chain.mine_pending_transactions()
    return block


if __name__ == "__main__":
    log_hash = hash_entire_log()
    signature = sign_log(log_hash)
    block = store_in_blockchain(log_hash, signature)

    print("\n✔ Log hash stored in blockchain!")
    print(f"Hash: {log_hash}")
    print(f"Signature: {signature}")
    print(f"Stored in Block #{block.index}")
