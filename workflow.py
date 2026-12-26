"""Exercise TOTP verification across allowed time windows and rejection cases using a documented demonstration secret; report only match results."""
from app import totp, verify

def run(data):
    secret = 'GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ'
    rows = []
    for case in data['cases']:
        code = totp(secret, case['issued'])
        if case.get('invalid'):
            code = str((int(code) + 1) % 1000000).zfill(6)
        rows.append({'issued': case['issued'], 'checked': case['checked'], 'accepted': verify(secret, code, case['checked'], case.get('window', 1))})
    return {'checks': rows, 'accepted': sum((r['accepted'] for r in rows)), 'rejected': sum((not r['accepted'] for r in rows))}
