import os
import csv,subprocess,concurrent.futures,pathlib,xml.etree.ElementTree as ET
stores=list(csv.reader(open('stores.csv')))
assert len(stores)==len(set(u.split('=')[-1] for n,u in stores))==128
def fetch(u):
    key=u.split('=')[-1] if 'bvh=' in u else 'main'
    path=pathlib.Path('cache')/key
    for _ in range(3):
        try:
            subprocess.run(['curl','-fsSL','--max-time','120','--compressed','-H','Cache-Control: no-cache','-o',str(path),u],check=True)
            if next(ET.iterparse(path,events=['start']))[1].tag=='rss':
                print(key,path.stat().st_size,flush=True)
                return
        except Exception as exc: print(key,exc,flush=True)
    raise ValueError(key)
if __name__=='__main__':
    pathlib.Path('cache').mkdir(exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        list(pool.map(fetch,([os.environ['MAIN_FEED']] if os.getenv('MAIN_FEED') else [])+[u for n,u in stores]))
