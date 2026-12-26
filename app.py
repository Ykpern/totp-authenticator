import base64,hashlib,hmac,struct,time

def totp(secret,now=None,digits=6,step=30):
    if now is None:now=time.time()
    key=base64.b32decode(secret.upper()+"="*((-len(secret))%8));counter=int(now)//step
    digest=hmac.new(key,struct.pack(">Q",counter),hashlib.sha1).digest()
    offset=digest[-1]&15
    n=int.from_bytes(digest[offset:offset+4],"big")&0x7fffffff
    return str(n%(10**digits)).zfill(digits)
def verify(secret,code,now,window=1):
    return any(hmac.compare_digest(totp(secret,now+i*30),code) for i in range(-window,window+1) if now+i*30>=0)
if __name__=="__main__":
    # RFC-style demonstration secret; never use it for a real account.
    print(totp("GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ",59,8))
