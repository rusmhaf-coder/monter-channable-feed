import csv, gzip, re, json, os
from collections import Counter
from decimal import Decimal
from pathlib import Path
from xml.sax.saxutils import escape
from fetch import stores,ET
from datetime import datetime, timezone
G='{http://base.google.com/ns/1.0}'
def items(path):
    for _,node in ET.iterparse(path):
        if node.tag=='item':
            d={x.tag[len(G):]:(x.text or '').strip() for x in node if x.tag.startswith(G)}
            if node.findtext('title'): d['title']=node.findtext('title').strip()
            node.clear()
            yield d
def valid_price(v):
    return re.fullmatch(r'[0-9]+(?:\.[0-9]{1,2})? NOK',v) and Decimal(v.split()[0])>0
keys='store_code id price sale_price sale_price_effective_date availability quantity pickup_method pickup_sla pickup_cost'.split()
def normalize(d,code):
    if d.get('store_code')!=code or not 0<len(d.get('id',''))<=50:
        raise ValueError((code,d.get('store_code'),d.get('id')))
    if d.get('availability') not in ('in_stock','out_of_stock','limited_availability','on_display_to_order'):
        raise ValueError((code,d['id'],'availability'))
    flags=[]
    for key in ('price','sale_price'):
        if d.get(key,'').startswith('.'):
            d[key]='0'+d[key]
            flags.append('prisformat')
    if not valid_price(d.get('price','')) or ('sale_price' in d and
        (not valid_price(d['sale_price']) or Decimal(d['sale_price'].split()[0])>=Decimal(d['price'].split()[0]))):
        flags.append('utelatt_prisrad')
    if d.get('pickup_method','buy') not in ('buy','reserve','ship_to_store','not_supported'):
        raise ValueError((code,d['id'],'pickup_method'))
    q=d.get('quantity','')
    if not re.fullmatch(r'[0-9]+(?:[.][0-9]+)?',q):
        raise ValueError((code,d['id'],'invalid quantity',q))
    raw=Decimal(q)
    units=int(raw)
    if raw!=units:
        flags.append('avrundet_ned')
        if units==0: flags.append('under_en')
    d['quantity']=str(units)
    if units==0:
        d['availability']='out_of_stock'
    elif units<3 and d['availability']=='in_stock':
        d['availability']='limited_availability'
    return flags
from google_codes import GOOGLE_CODES

def output_codes(mapping):
    sources={url.split('=')[-1] for _,url in stores}
    if set(mapping)-sources or any(not v or v.strip()!=v for v in mapping.values()):
        raise ValueError('Invalid Google store code mapping')
    result={k:mapping.get(k,k) for k in sources}
    if len(set(result.values()))!=len(stores):
        raise ValueError('Duplicate Google store code')
    return result

def run():
    codes=output_codes(GOOGLE_CODES)
    main={d['id']:(d.get('price'),d.get('sale_price'),d.get('title')) for d in items('cache/main')} if Path('cache/main').exists() else {}
    counts=Counter()
    ids=set()
    details=[]
    prior=Path('status.json')
    previous=json.loads(prior.read_text())['stores'] if prior.exists() else {}
    with gzip.open('inventory.tmp','wt',encoding='utf8',compresslevel=6) as out,open('issues.csv','w',encoding='utf-8-sig') as report:
        w=csv.writer(report,delimiter=';')
        w.writerow(['Varehus','Kildekode','Google-kode','Varenummer','Tittel','Antall i kilde','Pris lokalt','Tilbud lokalt','Pris hovedfeed','Tilbud hovedfeed','Kontroll'])
        out.write('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel><title>Montér Norge</title><link>https://www.monter.no/</link><description>Local inventory</description>\n')
        for name,url in stores:
            code=url.split('=')[-1]
            seen=set()
            c=Counter()
            for d in items('cache/'+code):
                q=d.get('quantity')
                flags=normalize(d,code)
                d['store_code']=codes[code]
                i=d['id']
                if i in seen: raise ValueError(('duplicate',code,i))
                seen.add(i)

                p,s,t=main.get(i,(None,None,None))
                if main:
                    if i not in main: flags.append('mangler_id')
                    else:
                        if p!=d['price']: flags.append('ulik_pris')
                        if s!=d.get('sale_price'): flags.append('ulikt_tilbud')
                if flags:
                    w.writerow([name,code,codes[code],i,t,q,d['price'],d.get('sale_price'),p,s,', '.join(flags)])
                c.update(flags)
                if 'utelatt_prisrad' in flags: continue
                c[d['availability']]+=1
                ids.add(i)
                c['rows']+=1
                c[d.get('pickup_method','uten_hentemetode')]+=1
                c['uten_hentetid']+=int('pickup_sla' not in d)
                out.write('<item>'+''.join(f'<g:{k}>{escape(d[k])}</g:{k}>' for k in keys if d.get(k))+'</item>\n')
            if not seen and code=='354' and not previous.get(code,{}).get('rows'):
                c.update({'rows':0,'tom_kilde':1})
                w.writerow([name,code,codes[code]]+['']*7+['tom_kilde'])
                print('::warning::Montér Bømlo (354) has no stock records')
            elif not c['rows'] or c['rows']<len(seen)*0.95 or c['rows']<previous.get(code,{}).get('rows',0)*0.7:
                raise ValueError(('empty or large drop',code,len(seen)))
            details.append((code,dict(name=name,google_store_code=codes[code],**c)))
            counts.update(c)
        out.write('</channel></rss>\n')
    with gzip.open('inventory.tmp') as stream:
        if sum(1 for row in items(stream))!=counts['rows']: raise ValueError('XML verification failed')
    summary=dict(updated=datetime.now(timezone.utc).isoformat(),products=len(ids),totals=counts,main_checked=bool(main))
    print(summary,flush=True)
    prior.write_text(json.dumps(dict(**summary,stores=dict(details)),ensure_ascii=False,indent=2)+'\n')
    os.replace('inventory.tmp','inventory.xml.gz')
if __name__=='__main__': run()
