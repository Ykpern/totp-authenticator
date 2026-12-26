from otp_engine import totp, verify
key = 'GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ'
assert totp(key, 59, 8) == '94287082'
assert verify(key, totp(key, 60), 90)
assert not verify(key, totp(key, 60), 600)
print('TOTP test vector passed')
