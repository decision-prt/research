"""Verify every row of data/decisions.csv against the DecisionPrint production public key.
Signed message = b"DecisionPrint/v1/print" + b"\\x00" + sha256 digest (32 bytes) of the sealed Print.
Usage: python3 scripts/verify_signatures.py data/decisions.csv data/production_public_key.pem
Requires: pip install cryptography"""
import base64, csv, hashlib, sys
from cryptography.hazmat.primitives.serialization import load_pem_public_key
rows = list(csv.DictReader(open(sys.argv[1])))
pem = open(sys.argv[2], 'rb').read()
print('public key sha256:', hashlib.sha256(pem).hexdigest())
pk = load_pem_public_key(pem)
ok = bad = 0
for r in rows:
    sig = r['signature_ed25519_base64url']; sig = base64.urlsafe_b64decode(sig + '=' * (-len(sig) % 4))
    try:
        pk.verify(sig, b'DecisionPrint/v1/print\x00' + bytes.fromhex(r['sha256'])); ok += 1
    except Exception:
        bad += 1; print('FAIL', r['batch_et'], r['model'], r['symbol'])
print(f'{ok} verified, {bad} failed')
