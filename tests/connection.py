"""Offline checks at the signed handoff boundary; no host, key or live login required."""
import base64
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/lib'))
from handoff import verify, origin

EXAMPLE = ROOT / 'docs/contracts/connection-v1'
PACKAGE = (EXAMPLE / 'package.example.json').read_bytes()
TRUST = (EXAMPLE / 'trust.example.json').read_bytes()
NOW = json.loads((EXAMPLE / 'cases.json').read_bytes())['clock']
ISSUER = 'https://tre.example.org'


class Verification(unittest.TestCase):
    def test_signed_public_fixture(self):
        data = verify(PACKAGE, TRUST, ISSUER, NOW)
        self.assertEqual(data['client_version'], '0.18.2')
        self.assertEqual(data['runtime'], 'https://runtime.example.org:8443')
        self.assertEqual(len(data['datastores']), 2)

    def test_current_independent_trust_and_exact_bytes(self):
        altered = json.loads(PACKAGE)
        altered['payload'] = base64.b64encode(base64.b64decode(altered['payload']) + b' ').decode()
        for content in [json.dumps(altered).encode(), PACKAGE + b'{}', b'{"signature":"",' + PACKAGE[1:],
                        b' ' * 1048576 + PACKAGE]:
            with self.assertRaises(ValueError):
                verify(content, TRUST, ISSUER, NOW)
        for clock in [1799999999, 1800003600]:
            with self.assertRaises(ValueError):
                verify(PACKAGE, TRUST, ISSUER, clock)
        for change in [dict(revision=8), dict(revision=7.0), dict(issuer='https://other.example.org'),
                       dict(client_version='0.18.3'), dict(signer='A'*43+'='), dict(bootstrap_sha256='0'*64)]:
            with self.assertRaises(ValueError):
                verify(PACKAGE, json.dumps(dict(json.loads(TRUST), **change)).encode(), ISSUER, NOW)

    def test_only_canonical_https_origins(self):
        for value in ['http://host', 'https://user@host', 'https://host/', 'https://host#',
                      'https://host:443', 'https://host?secret', 'https://host\n', 'https://host:0',
                      'https://host:088', 'https://host\\evil', 'https://host:99999']:
            with self.assertRaises(ValueError, msg=value):
                origin(value)


if __name__ == '__main__':
    unittest.main()
