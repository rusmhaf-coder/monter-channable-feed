from merge import *
def sample(**kwargs):
    return dict(id='101',price='12.00 NOK',availability='in_stock',store_code='169')|kwargs
for q in ('0.10','3.15','-1',''):
    d=sample(quantity=q)
    assert 'utelatt_antall' in normalize(d,'169') and 'quantity' not in d
d=sample(quantity='0')
normalize(d,'169')
assert d['availability']=='out_of_stock'
d=sample(price='.71 NOK',quantity='1')
normalize(d,'169')
assert d['price']=='0.71 NOK' and d['quantity']=='1'
assert 'utelatt_prisrad' in normalize(sample(price='.00 NOK'),'169')
try: normalize(sample(),'372')
except ValueError: pass
else: raise AssertionError
