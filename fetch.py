"""Fetches what the list is made from into lists/: one polite request for each file, once a week. A source that does not answer, or has nothing for the new season yet, ends the run; the published list then simply stays."""
import datetime,io,os,re,sys,time,urllib.request,zipfile
today=datetime.datetime.now(datetime.timezone.utc).date(); last_sunday=lambda y,m: datetime.date(y,m,31)-datetime.timedelta((datetime.date(y,m,31).weekday()+1)%7); spring,autumn=last_sunday(today.year,3),last_sunday(today.year,10)
s='a%02d'%(today.year%100) if spring<=today<autumn else 'b%02d'%((today.year-(today<spring))%100); print('season',s.upper()); os.makedirs('lists',exist_ok=True)
FILES={'sked.csv':(f'http://www.eibispace.de/dx/sked-{s}.csv',200_000),'readme.txt':('http://www.eibispace.de/dx/README.TXT',50_000),'hfcc.txt':(f'http://www.hfcc.org/data/{s}/{s}allx2.zip',100_000),'kiwis.js':('http://rx.linkfanel.net/kiwisdr_com.js',300_000)}
for name,(url,least) in FILES.items():
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; schedule reader)'}),timeout=90) as a: b=a.read(20_000_000)
    if url.endswith('.zip'): z=zipfile.ZipFile(io.BytesIO(b)); b=z.read(next(n for n in z.namelist() if re.fullmatch(r'(?i)'+s+r'all\d+\.txt',n)))
    if len(b)<least: sys.exit(f'{name}: only {len(b)} bytes, that cannot be the list')
    open('lists/'+name,'wb').write(b); print(name,len(b),'bytes'); time.sleep(3)
