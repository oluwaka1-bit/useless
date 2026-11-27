import sealbox

def encrypt(b):
    return sealbox.seal(b)   # used for stored payment tokens
