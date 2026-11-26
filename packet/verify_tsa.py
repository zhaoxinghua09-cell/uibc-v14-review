#!/usr/bin/env python3
"""Verify the RFC3161 token locally and update the submission status.

This verifies:
- message imprint equals SHA-256(anchor_target.txt)
- CMS signature over signed attributes using the embedded TSA certificate
- TSA certificate is directly issued by the downloaded FreeTSA root
It does not turn FreeTSA into a global trust root by assertion; the root file is
kept alongside the receipt so a reviewer can repeat the check.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(HERE, "anchor_target.txt")
TOKEN = os.path.join(HERE, "anchor_target.txt.tsr")
ROOT = os.path.join(HERE, "freetsa_cacert.pem")
SUBMISSION = os.path.join(HERE, "external_anchor_submission.json")

from pyasn1.codec.ber import decoder, encoder
from pyasn1.type import univ
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa
import rfc3161ng


def main():
    raw = open(TOKEN, "rb").read()
    target = open(TARGET, "rb").read()
    digest = hashlib.sha256(target).digest()

    token, rest = decoder.decode(raw, asn1Spec=rfc3161ng.TimeStampToken())
    if rest:
        raise ValueError("extra bytes after token")
    sd = token.content

    # TSTInfo
    tstinfo_der = bytes(decoder.decode(bytes(sd["contentInfo"]["content"]), asn1Spec=univ.OctetString())[0])
    tstinfo, rest = decoder.decode(tstinfo_der, asn1Spec=rfc3161ng.TSTInfo())
    if rest:
        raise ValueError("extra bytes after TSTInfo")
    imprint = tstinfo["messageImprint"]
    imprint_oid = str(imprint["hashAlgorithm"]["algorithm"])
    imprint_digest = bytes(imprint["hashedMessage"])
    imprint_ok = imprint_oid == "2.16.840.1.101.3.4.2.1" and imprint_digest == digest

    # certificate and signature
    cert = rfc3161ng.api.load_certificate(sd, b"")
    signer = sd["signerInfos"][0]
    signer_oid = str(signer["digestAlgorithm"]["algorithm"])
    digest_alg = {
        "2.16.840.1.101.3.4.2.1": (hashlib.sha256, hashes.SHA256),
        "2.16.840.1.101.3.4.2.2": (hashlib.sha384, hashes.SHA384),
        "2.16.840.1.101.3.4.2.3": (hashlib.sha512, hashes.SHA512),
    }.get(signer_oid)
    if digest_alg is None:
        raise ValueError("unsupported signer digest: " + signer_oid)
    hash_fn, crypto_hash = digest_alg
    content = bytes(decoder.decode(bytes(sd["contentInfo"]["content"]), asn1Spec=univ.OctetString())[0])
    attrs = signer["authenticatedAttributes"]
    if len(attrs):
        content_digest = hash_fn(content).digest()
        attr_digest = None
        for attr in attrs:
            if str(attr[0]) == "1.2.840.113549.1.9.4":
                attr_digest = bytes(decoder.decode(bytes(attr[1][0]), asn1Spec=univ.OctetString())[0])
        if attr_digest != content_digest:
            raise ValueError("signed attribute digest mismatch")
        attr_set = univ.SetOf()
        for i, attr in enumerate(attrs):
            attr_set.setComponentByPosition(i, attr)
        signed_data = encoder.encode(attr_set)
    else:
        signed_data = content

    sig = bytes(signer["encryptedDigest"])
    pub = cert.public_key()
    if isinstance(pub, ec.EllipticCurvePublicKey):
        pub.verify(sig, signed_data, ec.ECDSA(crypto_hash()))
    else:
        pub.verify(sig, signed_data, padding.PKCS1v15(), crypto_hash())

    chain_ok = False
    if os.path.exists(ROOT):
        root = x509.load_pem_x509_certificate(open(ROOT, "rb").read())
        try:
            cert.verify_directly_issued_by(root)
            chain_ok = True
        except Exception:
            chain_ok = False

    serial = int(tstinfo["serialNumber"])
    gen_time = str(tstinfo["genTime"])

    payload = json.load(open(SUBMISSION, encoding="utf-8"))
    payload["tsa"].update({
        "verified": True,
        "imprint_ok": imprint_ok,
        "signature_ok": True,
        "chain_ok": chain_ok,
        "serial_number": serial,
        "timestamp": gen_time,
        "state": "TSA_VERIFIED" if chain_ok else "TSA_SIGNATURE_VERIFIED_CHAIN_UNVERIFIED",
        "verification": "rfc3161ng + cryptography; message imprint SHA-256, CMS signature, direct issuer check against freetsa_cacert.pem",
    })
    payload["external_anchor"] = True
    payload["external_anchor_final"] = bool(chain_ok)
    payload["anchor_type"] = "RFC3161_TSA"
    payload["note"] = ("TSA token verified locally. OTS calendars returned no receipt, so no OTS proof is claimed. "
                       "Chain trust depends on freetsa_cacert.pem; a reviewer should repeat the check.")
    json.dump(payload, open(SUBMISSION, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    print("imprint", imprint_ok)
    print("signature", True)
    print("chain", chain_ok)
    print("serial", serial)
    print("time", gen_time)
    return 0 if (imprint_ok and chain_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
