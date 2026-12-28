"""Verify connection-v1 bytes. Neither the envelope nor the payload selects a trust source."""
import base64
import hashlib
import http.client
import ipaddress
import json
import re
import unicodedata
import uuid
from urllib.parse import urlsplit

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.9 and 3.10
    import tomli as tomllib

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

LIMIT = 1024**2
TRUST_PATH = '/.well-known/ahri-tre-workstation-v1.json'
COMMON = 'issuer deployment_id revision bootstrap_sha256 client_version'


def require(ok):
    if not ok:
        raise ValueError('Invalid connection package or current trust.')


def document(raw, limit=LIMIT):
    def unique(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs))
        return result

    def invalid(_):
        raise ValueError('Expected exact integers.')

    require(0 < len(raw) <= limit)
    obj = json.loads(raw.decode('utf-8'), object_pairs_hook=unique,
                     parse_float=invalid, parse_constant=invalid)
    require(isinstance(obj, dict))
    return obj


def fields(obj, names):
    require(isinstance(obj, dict) and set(obj) == set(names.split()))


def origin(text):
    require(isinstance(text, str) and text.isascii() and text.isprintable())
    parts = urlsplit(text)
    host = parts.hostname
    require(host and len(host) <= 253)
    if ':' in host:
        host = f'[{ipaddress.IPv6Address(host).compressed}]'
        require('%' not in host)
    elif re.fullmatch('[0-9.]+', host):
        host = str(ipaddress.IPv4Address(host))
    else:
        require(all(re.fullmatch('[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', label)
                    for label in host.split('.')))
    port = parts.port
    require(port not in (0, 443) and text == 'https://' + host + (f':{port}' if port else ''))
    return parts


def current_trust(issuer):
    parts = origin(issuer)
    # One direct request, normal HTTPS verification, no cookie jar, redirects or retries.
    conn = http.client.HTTPSConnection(parts.hostname, parts.port, timeout=15)
    try:
        conn.request('GET', TRUST_PATH, headers={'Cache-Control': 'no-cache, no-store',
                                                'Accept': 'application/json'})
        with conn.getresponse() as response:
            require(response.status == 200 and response.headers.get_content_type() == 'application/json'
                    and not response.getheader('Content-Encoding'))
            raw = response.read(65537)
            length = response.getheader('Content-Length')
            require(0 < len(raw) <= 65536 and (length is None or length == str(len(raw))))
            return raw
    finally:
        conn.close()


def decode(text, length=None):
    require(isinstance(text, str))
    raw = base64.b64decode(text, validate=True)
    require(base64.b64encode(raw).decode() == text and (length is None or len(raw) == length))
    return raw


def identity(text):
    require(isinstance(text, str))
    parsed = uuid.UUID(text)
    require(parsed.int and str(parsed) == text)


def integer(number):
    require(type(number) is int and 0 <= number < 2**53)


def label(text, selector=False):
    require(isinstance(text, str) and text.strip() and
            all(unicodedata.category(c) not in ('Cc', 'Cs') for c in text))
    if selector:
        require(not text.startswith('-') and not any(c.isspace() for c in text))


def bindings(rows):
    require(isinstance(rows, list) and 1 <= len(rows) <= 128)
    ids, keys, profiles = set(), set(), set()
    result = []
    for row in rows:
        fields(row, 'datastore_id datastore_key display_name execution_profiles')
        uid, key = row['datastore_id'], row['datastore_key']
        identity(uid)
        label(key, True)
        label(row['display_name'])
        require(uid not in ids and key not in keys)
        ids.add(uid)
        keys.add(key)
        choices = row['execution_profiles']
        require(isinstance(choices, list) and choices)
        for name in choices:
            label(name, True)
            require(name not in profiles)
            profiles.add(name)
        result.append(dict(id=uid, key=key, display_name=row['display_name'],
                           execution_profiles=sorted(choices)))
    return sorted(result, key=lambda row: row['id'])


def verify(raw, metadata, issuer, now):
    origin(issuer)
    trust = document(metadata, 65536)
    fields(trust, COMMON + ' signer')
    require(trust['issuer'] == issuer)
    identity(trust['deployment_id'])
    integer(trust['revision'])
    require(trust['revision'] > 0 and isinstance(trust['client_version'], str) and
            re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', trust['client_version']))
    envelope = document(raw)
    fields(envelope, 'payload signature')
    body = decode(envelope['payload'])
    key = Ed25519PublicKey.from_public_bytes(decode(trust['signer'], 32))
    try:
        key.verify(decode(envelope['signature'], 64), body)
    except InvalidSignature:
        raise ValueError('Signature mismatch.') from None
    data = document(body)
    fields(data, COMMON + ' kind issued_at expires_at client_toml datastores')
    for field in ('issued_at', 'expires_at', 'revision'):
        integer(data[field])
    require(data['kind'] == 'ahri-tre.connection.v1' and all(data[k] == trust[k] for k in COMMON.split()))
    require(data['issued_at'] <= now < data['expires_at'] == data['issued_at'] + 3600)
    text = data['client_toml']
    require(isinstance(text, str) and hashlib.sha256(text.encode()).hexdigest() == data['bootstrap_sha256'])
    # Closed projection for review. The installed native parser is independently mandatory.
    config = tomllib.loads(text)
    fields(config, 'version deployment_id trusted_runtime_origin deployment_ca_certificates')
    integer(config['version'])
    require(config['version'] == 1 and config['deployment_id'] == data['deployment_id'])
    cas = config['deployment_ca_certificates']
    require(isinstance(cas, list) and cas and all(isinstance(ca, str) and re.fullmatch(
        r'-----BEGIN CERTIFICATE-----[A-Za-z0-9+/=\r\n]+-----END CERTIFICATE-----\s*', ca) for ca in cas))
    origin(config['trusted_runtime_origin'])
    return dict(trust, runtime=config['trusted_runtime_origin'], bootstrap=text.encode(),
                datastores=bindings(data['datastores']), expires_at=data['expires_at'])
