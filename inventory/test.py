from merge import *
def sample(**kwargs):
    return dict(id='101',price='12.00 NOK',availability='in_stock',store_code='169')|kwargs
for q,n,a in [('0.72','0','out_of_stock'),('1.9','1','limited_availability'),('2','2','limited_availability'),('3.15','3','in_stock'),('2440.72','2440','in_stock')]:
    d=sample(quantity=q)
    normalize(d,'169')
    assert (d['quantity'],d['availability'])==(n,a)
for q in ('-1','','x'):
    try: normalize(sample(quantity=q),'169')
    except ValueError: pass
    else: raise AssertionError
d=sample(quantity='5',availability='out_of_stock')
normalize(d,'169')
assert d['availability']=='out_of_stock'
d=sample(quantity='0')
normalize(d,'169')
assert d['availability']=='out_of_stock'
d=sample(price='.71 NOK',quantity='1')
normalize(d,'169')
assert d['price']=='0.71 NOK' and d['quantity']=='1'
assert 'utelatt_prisrad' in normalize(sample(price='.00 NOK',quantity='1'),'169')
try: normalize(sample(),'372')
except ValueError: pass
else: raise AssertionError

codes=output_codes(GOOGLE_CODES)
assert len(codes)==128 and codes['722']=='278113' and codes['169']=='169'
for bad in ({'722':'169'},{'missing':'1'},{'722':''}):
    try: output_codes(bad)
    except ValueError: pass
    else: raise AssertionError(bad)

assert codes['728']=='278118' and codes['nx-adbf210000-1']=='302973'
