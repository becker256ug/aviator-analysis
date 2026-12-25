import hashlib
import hmac

def verify_round(server_seed, client_seed, nonce, committed_hash):
    hash_ok = hashlib.sha256(server_seed.encode()).hexdigest() == committed_hash
    msg = f"{client_seed}:{nonce}".encode()
    digest = hmac.new(server_seed.encode(), msg, hashlib.sha256).hexdigest()
    e = int(digest[:13], 16) / 16**13 * 100
    if e < 4:
        return 1.00, hash_ok
    result = int(100 * 2**52 / (e * 2**52 - e)) / 100
    return max(1.00, result), hash_ok

if __name__ == "__main__":
    multiplier, ok = verify_round(
        server_seed="REVEALED_SERVER_SEED",
        client_seed="YOUR_CLIENT_SEED",
        nonce=1,
        committed_hash="PRE_PUBLISHED_SHA256_HEX",
    )
    print(f"Hash commitment verified: {ok}")
    print(f"Computed crash multiplier: {multiplier}x")
