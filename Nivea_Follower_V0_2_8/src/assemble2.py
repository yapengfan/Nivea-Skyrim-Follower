from d2 import *
def combat_length(n):
    with ZipFile(BASE) as z:
        b=z.read(next(s for s in z.namelist() if s.lower().endswith(('_00000a33_1.fuz' if n==221 else '_00000a37_1.fuz'))))
        offset=b.index(b'dpds')
        return I(b,offset+4+I(b,offset+4))/88200
