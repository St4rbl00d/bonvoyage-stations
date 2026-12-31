"""Shortwave tables for the radio: who broadcasts when, from where, for whom, and the public receivers that may be used.
usage: make_shortwave.py [number of the day, 1]      reads build/shortwave/{sked.csv,readme.txt,kiwis.js}, writes src/voyager/sw_table.c (built in) and build/stations/ (the same as a file, for radios to fetch: src/voyager/pack.c)
Schedule and sites: EiBi (http://www.eibispace.de), free for any use, also inside other software. Receivers: the map's list (http://rx.linkfanel.net/kiwisdr_com.js).
Only receivers whose owners allow outside programs (ext_api above 0), and, once tools/kiwi_check.py has asked around, only those that answered at least once."""
import re,json,math,sys,os,collections,unicodedata,datetime
# The same program runs in two places. In BonVoyage's own (private) folder it also writes the tables that are built into the radio's firmware. In the public one, bonvoyage-stations, GitHub runs it every week and only the file for the
# radios comes out; what was looked up by hand is then taken from witness.json, which the private run writes.
ALONE=not os.path.exists('src/voyager/app.h'); OUT='' if ALONE else 'build/stations/'; WITNESS=json.load(open('witness.json',encoding='utf8')) if ALONE else dict(paper=[],keep=[],quiet=[])
NUDGE={(5930,'World Music Radio'):-11}      # stations that are not where the schedule says, in 100 Hz: measured on 30 December 2026 by five receivers (tools/kiwi_iq.py); nine of ten others were within 41 Hz
from urllib.parse import urlparse
D='lists/' if ALONE else 'build/shortwave/'; R=open(D+'readme.txt',encoding='latin1').read().split('\n'); S=[l.rstrip('\n').split(';') for l in open(D+'sked.csv',encoding='latin1')][1:]
OFFICIAL=[(120,2300,2495),(90,3200,3400),(75,3900,4000),(60,4750,5060),(49,5900,6200),(41,7200,7450),(31,9400,9900),(25,11600,12100),(22,13570,13870),(19,15100,15830),(16,17480,17900),(15,18900,19020),(13,21450,21850),(11,25670,26100)]
# Many real broadcasters stand a little outside the official bands (WRMI, Voice of America, WINB, WBCQ, the pirates round 6900 kHz, the time signals): since 31 December 2026 they count to the nearest band. The same numbers stand in shortwave.c.
BANDS=[(120,2300,2500),(90,3150,3450),(75,3900,4050),(60,4490,5150),(49,5700,6325),(41,6800,8010),(31,9000,10005),(25,11450,12200),(22,13500,13900),(19,15000,15900),(16,17400,18000),(15,18850,19050),(13,21400,21900),(11,25600,26100)]
# Outside the official bands also ships, aircraft, weather and spies; and Sound of Hope, which hops over hundreds of odd frequencies with 100 W to escape the jammers
NOBODYS=re.compile(r'Sound of Hope|Spy|Navy|USCG|Marit|Aeradio|Air Force|Ejercito|Met(eo)?\b|Fax|HFDL|LDOC|Numbers|^[A-Z]{3} (?!Voice|News|Argentina|Cusco)|^VMW|^HLL|(New York|Auckland|San Francisco|Brisbane|Nadi|Tahiti|Piarco|Santa Maria|Gander|Iceland|Tokyo|Chennai|Kolkata|Mumbai) R')
NEVER=re.compile(r'DIGITAL|Jammer|Volmet|Firedrake|RTTY|FSK|USB|LSB|NZART|Filler|Various Stations|HF Trading|RFID|Spy Numbers|Star-Star')      # not a voice in AM, or no station
SPEAK={'RTM Sabah V FM':'ML','Radio Mi Amigo':'E,NL','RealMix Radio':'E','Thazin Radio':''}      # real stations whose language the schedule leaves open: they were missing until 31 December 2026
TIME={'WWV ':('WWV Time Signal','E'),'WWVH':('WWVH Time Signal','E'),'BPM ':('BPM Time Signal','M'),'HLA ':('HLA Time Signal','K')}      # they tell the time with a voice, day and night
# Weirdness: what is no programme for anybody, and never stops. The number stations themselves come from priyom.org, fetched by the radio every day (weird.c). On the upper sideband, all of them.
ODD={'The Buzzer':'Buzzing, day and night','The Pip':'Beeping, day and night','The Squeaky Wheel':'Squeaking, day and night'}
NAMES={'The Pip Rostov':'The Pip','Various pirates':'US Pirates','Scandinavian Weekend R.':'Scandinavian Weekend Radio','SuperStation 99.7 RK FM':'Radio Kuwait SuperStation','R.Argentina al Exterior':'RAE Argentina','R.Sedaye Zindagi':'Radio Sedaye Zindagi'}
# The day the lists were looked at last, and the season: tools/make_shortwave.py leaves out what is over by then, what is only on the air in the other half of the year, and what nobody has heard for two years.
TODAY=datetime.date(2026,12,31)                                         # tools/refresh_shortwave.py writes this line
if ALONE: TODAY=datetime.date.fromisoformat(os.environ['DAY']) if os.environ.get('DAY') else datetime.datetime.now(datetime.timezone.utc).date()
last_sunday=lambda y,m: datetime.date(y,m,31)-datetime.timedelta((datetime.date(y,m,31).weekday()+1)%7); SPRING,AUTUMN=last_sunday(TODAY.year,3),last_sunday(TODAY.year,10); SUMMER=SPRING<=TODAY<AUTUMN
END=(AUTUMN if SUMMER else last_sunday(TODAY.year+(TODAY>=AUTUMN),3))-datetime.timedelta(1); OTHER='4' if SUMMER else '5'; SEASON='%s%02d'%('A' if SUMMER else 'B',(TODAY.year-(TODAY<SPRING))%100); print('season',SEASON,'until',END)
S+=[(l.rstrip('\n').split(';')+['']*3)[:11] for l in open('more.txt' if ALONE else 'tools/shortwave_more.txt',encoding='utf8') if l.strip() and l[0]!='#']
part=lambda a,b: R[next(i for i,l in enumerate(R) if re.search(a,l)):next((i for i,l in enumerate(R) if re.search(b,l)),len(R))]
def codes(lines,pat):
    o={}
    for l in lines:
        m=re.match(pat,l)
        if m and m[1] not in o: o[m[1]]=re.split(r'\s*[:(\[,/;]| {2,}|\s-\s',m[2].strip())[0].strip()
    return o
i1=next(i for i,l in enumerate(R) if re.search(r'^\s+E\s+English',l)); i0=next(i for i,l in enumerate(R) if re.search(r'^\s+AB\s+Abkhaz',l)); i2=next(i for i,l in enumerate(R) if re.search(r'^\s+AFG\s+Afghan',l)); i3=next(i for i,l in enumerate(R) if 'One-letter or two-letter codes for different transmitter' in l)
LANG=codes(R[i0:i2-3],r'^ {2,4}([A-Z][A-Z\-]{0,3})\s+(\S.*)'); LAND=codes(R[i2-2:i3],r'^ {2,4}([A-Z]{1,3})\s+(\S.*)'); AREA=codes(R[i2:i3],r'^ {2,6}([A-Z][A-Za-z]{1,3})\s+-?\s*(\S.*)')
LANG.update(E='English',F='French',S='Spanish',A='Arabic',P='Portuguese',D='German',M='Mandarin',C='Chinese',R='Russian',I='Italian',J='Japanese',K='Korean',FS='Persian',G='Greek')
AREAS=dict(In='India',Af='Africa',Am='America',As='Asia',C='Central',E='East',W='West',N='North',S='South',Eu='Europe',ME='Middle East',FE='Far East',SEA='South East Asia',SAs='South Asia',Oc='Oceania',Car='Caribbean',Glo='the world',NAO='the North Atlantic',Cau='the Caucasus',CIS='former Soviet Union',LAm='Latin America',ENA='eastern North America',WNA='western North America',CNA='central North America',Sib='Siberia',Tib='Tibet',SEE='South East Europe',NIO='the Indian Ocean',IOc='the Indian Ocean',CeA='Central Asia',Pac='the Pacific')
def area(t):
    t=t.strip()
    if t in AREAS: return AREAS[t]
    if t in LAND: return LAND[t]
    m=re.match(r'^(C|E|W|N|S|NE|NW|SE|SW)(Af|Am|As|Eu|In|Oc)$',t)
    if m: return ' '.join({'N':'North','S':'South','E':'East','W':'West','C':'Central'}[c] for c in m[1])+' '+AREAS[m[2]]
    return ''
def pos(t):
    m=re.search(r"(\d{1,2})([NS])(\d{2})(?:'(\d{2})\"?)?-(\d{1,3})([EW])(\d{2})(?:'(\d{2})\"?)?",t)
    if m: a=int(m[1])+int(m[3])/60+int(m[4] or 0)/3600; o=int(m[5])+int(m[7])/60+int(m[8] or 0)/3600; return (-a if m[2]=='S' else a,-o if m[6]=='W' else o)
sites={}; cur=None
for l in R[i3:]:
    m=re.match(r'\s{2,4}([A-Z]{1,3}):\s*(.*)',l)
    if m: cur,rest=m[1],m[2]
    elif cur and re.match(r'\s{6,}\S',l): rest=l.strip()
    else: continue
    k=re.match(r"([A-Za-z]{1,2}\d?)-(.*)",rest); p=pos(rest)
    if p: n=re.sub(r'^[A-Z]-','',re.split(r'\s*[(\d"/]',k[2] if k else rest)[0].strip(' :,')); n=re.sub(r'(,| )[A-Z]{2}$| (FAN|CRI|VOA|KBS)$','',n).strip(); sites.setdefault((cur,k[1] if k else ''),(p,n[:24]))
NOWHERE={'USA':((40.5,-76.0),'the USA'),'E':((40.4,-3.7),'Spain'),'ARG':((-34.6,-58.4),'Buenos Aires'),'HOL':((52.2,5.5),'the Netherlands'),'B':((-19.9,-43.9),'Brazil'),'RUS':((55.7,37.6),'Russia'),'CLA':((46.0,10.0),'Europe')}      # "xx": nobody knows where exactly; the middle of where they are thought to be
HIDDEN={'Arirang Radio':('KOR',(37.5,127.0),'Korea'),'Radio Free Asia':('TWN',(23.7,120.4),'Taiwan'),'Estación 4940':('VEN',(7.6,-71.8),'Venezuela')}      # nobody has said where the transmitter is: the country it is made in, or that it was seen to use
STATES_B={'Bahia':(-12.9,-38.5),'Ceará':(-3.7,-38.5),'Paraná':(-25.4,-49.3)}
def site(r):
    s,c=r[7].strip(),r[3].strip()
    if s.startswith('@'): a,o,n=s[1:].split(',',2); return (c,(float(a),float(o)),n)
    if s in('/XUU','') and r[4] in HIDDEN: return HIDDEN[r[4]]
    if s in('xx','nf') and c in NOWHERE: p,n=NOWHERE[c]; q=next((k for k in STATES_B if c=='B' and k in r[4]),None); return (c,STATES_B[q],q) if q else (c,p,n)
    if s.startswith('/'): q=s[1:].split('-'); c,s=q[0],(q[1] if len(q)>1 else '')
    for k in ((c,s),(c,'')):
        if k in sites: return (c,)+sites[k]
    v=[x for (a,b),x in sites.items() if a==c]; return (c,)+v[0] if v else None
PLACES={'WWVH':'Kauai','La Habana sites Quivicán':'Havana','Station KSDA, Agat':'Guam','CRI-Bamako':'Bamako','FUE Brest':'Brest','FUO Toulon':'Toulon','Brasilia, Parque do Rode':'Brasilia','Monrovia ELWA':'Monrovia','Dushanbe airport':'Dushanbe','Santa Maria di Galeria':'Rome','Phin Oo Lwin, Mandalay':'Mandalay',"Ge'ermu":'Golmud','Valle de Vitor, San Luís':'San Luís','valle de Urubamba, Cusco':'Cusco','Puchaly, in Falenty':'Falenty','Copenhagen Hvidovre':'Copenhagen','Alphen aan den Rijn':'Alphen','Koror-Babeldaob':'Koror','Talata Volonondry':'Talata'}
place=lambda n: 'Naro-Fominsk' if n.startswith('Buzzer') else PLACES.get(n) or re.split(r'\s*[,\-]',n)[0].strip()
from zoneinfo import ZoneInfo; MIDDLE=datetime.datetime.combine(END-datetime.timedelta(70),datetime.time(12))                                  # in the middle of the season: its winter or summer time
ZONES=dict(IRL='Europe/Dublin',ARG='America/Argentina/Buenos_Aires',HWA='Pacific/Honolulu',S='Europe/Stockholm',NOR='Europe/Oslo',KGZ='Asia/Bishkek',VEN='America/Caracas',ALG='Africa/Algiers',ALS='America/Anchorage',ARM='Asia/Yerevan',ASC='Atlantic/St_Helena',BOL='America/La_Paz',BOT='Africa/Gaborone',BUL='Europe/Sofia',CAN='America/Toronto',CHN='Asia/Shanghai',CLM='America/Bogota',CUB='America/Havana',CVA='Europe/Rome',D='Europe/Berlin',DNK='Europe/Copenhagen',E='Europe/Madrid',EQA='America/Guayaquil',ETH='Africa/Addis_Ababa',F='Europe/Paris',FIN='Europe/Helsinki',G='Europe/London',GUM='Pacific/Guam',HOL='Europe/Amsterdam',IND='Asia/Kolkata',INS='Asia/Jakarta',IRN='Asia/Tehran',J='Asia/Tokyo',KOR='Asia/Seoul',KRE='Asia/Pyongyang',KWT='Asia/Kuwait',LBR='Africa/Monrovia',LUX='Europe/Luxembourg',MDG='Indian/Antananarivo',MEX='America/Mexico_City',MLA='Asia/Kuala_Lumpur',MLI='Africa/Bamako',MYA='Asia/Yangon',NZL='Pacific/Auckland',OMA='Asia/Muscat',PHL='Asia/Manila',PLW='Pacific/Palau',POL='Europe/Warsaw',PRU='America/Lima',ROU='Europe/Bucharest',RUS='Asia/Vladivostok',SLM='Pacific/Guadalcanal',SWZ='Africa/Mbabane',THA='Asia/Bangkok',TJK='Asia/Dushanbe',TUR='Europe/Istanbul',TWN='Asia/Taipei',UAE='Asia/Dubai',UZB='Asia/Tashkent',VTN='Asia/Ho_Chi_Minh',VUT='Pacific/Efate')
def zone(c,la,lo):
    z=ZONES.get(c)
    if c=='RUS' and lo<48: z='Europe/Moscow'
    if c=='USA': z='America/New_York' if lo>-86 else 'America/Chicago' if lo>-102 else 'America/Denver' if lo>-114 else 'America/Los_Angeles'
    if c=='AUS': z='Australia/Brisbane' if la>-29 and lo>138 else 'Australia/Perth' if lo<129 else 'Australia/Melbourne'
    if c=='B': z='America/Manaus' if lo<-57 else 'America/Sao_Paulo'
    if c=='INS' and lo>127: z='Asia/Jayapura'
    if not z: print('no time zone for',c,la,lo,'- taken from its longitude'); return round(lo/15)*4
    return round(MIDDLE.replace(tzinfo=ZoneInfo(z)).utcoffset().total_seconds()/900)
W=['Mo','Tu','We','Th','Fr','Sa','Su']
def days(d):                                                            # Monday is bit 0; 0: we cannot tell, leave it out
    d=d.strip()
    if d in('','daily'): return 127
    if re.fullmatch(r'[1-7]+',d): return sum(1<<int(c)-1 for c in set(d))
    m=re.fullmatch(r'(..)-(..)',d)
    if m and m[1] in W and m[2] in W: i,j=W.index(m[1]),W.index(m[2]); return sum(1<<k%7 for k in range(i,(j if j>=i else j+7)+1))
    q=re.findall(r'..',d.replace(',','')); return sum(1<<W.index(x) for x in set(q)) if q and all(x in W for x in q) and len(d.replace(',',''))%2==0 else 0
date=lambda t: (int(t[2:4])*32+int(t[:2])) if re.fullmatch(r'\d{4}',t or '') else 0
def when(r):                                                            # one entry of the schedule: the days of the week, the first and the last day, and whether it comes and goes. Several for "the first Saturday of the month"
    d,(a,b)=r[2].strip(),(date(re.sub(r'\[.*?\]','',x)) for x in (r[9],r[10])); rare=int(d[:3]=='irr' or d in('tent','test')); d=d[3:] if d[:3]=='irr' else '' if rare else d; one=lambda t:(127,t.month*32+t.day,t.month*32+t.day,0); every=[TODAY+datetime.timedelta(i) for i in range((END-TODAY).days+1)]
    if d=='alt': return []                                              # "not usually in use"
    m=re.fullmatch(r'(\d)\.(..)',d)
    if m: return [one(t) for t in every if W[t.weekday()]==m[2] and (t.day-1)//7+1==int(m[1])]
    m=re.fullmatch(r'(\d{1,2})([A-Z][a-z][a-z])',d)
    if m: return [one(t) for t in every if t.strftime('%-d%b')==d]
    if a and not b: b=END.month*32+END.day if any(t.month*32+t.day==a for t in every) else 0; a=a if b else 0      # "since then": over, unless it is still to come
    if b and not a: a=TODAY.month*32+TODAY.day
    if a and not any((a<=k<=b if a<=b else k>=a or k<=b) for k in (t.month*32+t.day for t in every)): return []
    w=days(d); return [(w,a,b,rare)] if w else []
AMERICAN=re.compile(r'Voice of America|^VoA|Radio Farda|Radio Mart|Radio Liberty|Radio Azadi')
SEEN_AT,PAPER,REAL=(collections.defaultdict(list) for _ in range(3))                                   # who else says that something is there: the broadcasters' own registrations (HFCC) and the DX Guides
def span(a,b): a,b=(int(x[:2])*60+int(x[2:4]) for x in (a,b)); b=b if b>a else b+1440; return {x%1440 for x in range(a,b)}
key=lambda r: ';'.join(r[:5]); PAPER_KEYS=set(WITNESS['paper']) if WITNESS.get('season')==SEASON else set(); KEEP_KEYS=set(WITNESS['keep']) if WITNESS.get('season')==SEASON else set()
try:
    for l in open(D+'hfcc.txt',encoding='latin1'):
        if l[0]!=';' and len(l)>95 and l[94]=='D': SEEN_AT[int(l[:5])].append(span(l[6:10],l[11:15]))
    for k,w,_,n_,_,_,note in json.load(open(D+'guides/freq.json')):
        s=span(*w.replace('v','').split('-')) if w[:1].isdigit() and '-' in w else set(range(1440))
        if not re.search(r'amming|USAGM reg|unregistered|registered with HFCC|Freq reg',n_+note): SEEN_AT[round(k)].append(s)
        if re.match(r'USAGM (reg|trans|test|main)',n_): PAPER[round(k)].append(s)
        elif AMERICAN.search(n_): REAL[round(k)].append(s)
except FileNotFoundError as e: print('without',e.filename)
# Small Dutch and Finnish stations have registered up to twenty frequencies each, day and night; in the night of 31 December 2026 a good receiver in Europe found none of fifteen (tools/air.py). Only where somebody has heard them in the last three months do they count as regular.
SMALL=re.compile(r'^(SunDance|Radio Piepzender|Radio Europa$|Radio Horizon|Radio Casanova|Radio Ambience|Roll FM)')
def on_paper(r,f):                                                      # Voice of America and its sisters came back in 2026 with many registrations that are not on the air yet: the guide says which. They count as "now and then", and are only tried when there is nothing better
    m=re.search(r'\[(\d\d)(\d\d)\]',r[9]+r[10])
    if SMALL.search(r[4]): return not m or (TODAY.year-2000)*12+TODAY.month-int(m[2])*12-int(m[1])>3
    if ALONE: return key(r) in PAPER_KEYS
    if not AMERICAN.search(r[4]) or (m and (TODAY.year-2000)*12+TODAY.month-int(m[2])*12-int(m[1])<=2): return False
    s=span(*r[1].split('-')); is_=sum(len(s&q) for q in PAPER.get(round(f),()))>=.5*len(s)>max([len(s&q) for q in REAL.get(round(f),())]+[0])
    if is_: WITNESS['paper'].append(key(r))
    return is_
def stale(r,f):                                                         # the schedule says when it was last heard: [MMYY]. More than two years ago, and nobody else has it: history
    m=re.search(r'\[(\d\d)(\d\d)\]',r[9]+r[10]); 
    if not m or int(m[2]+m[1])>=(TODAY.year-2002)*100+1: return False
    if ALONE and key(r) in KEEP_KEYS: return False
    s=span(*r[1].split('-')); is_=not any(len(s&q)>=min(len(s),len(q))*.4 for d in(-1,0,1) for q in SEEN_AT.get(round(f)+d,()))
    if not is_ and not ALONE: WITNESS['keep'].append(key(r))
    return is_
class Pool:
    def __init__(s): s.b=bytearray(b'\0'); s.at={'':0}
    def add(s,t):
        if t not in s.at: s.at[t]=len(s.b); s.b+=t.encode()+b'\0'
        return s.at[t]
TONGUE={'Haussa':'Hausa','Byelorussian':'Belarusian','KinyaRwanda-KiRundi service':'Kinyarwanda','Oriental Liturgy':'Liturgy','Himachali languages':'Himachali','Sefardi':'Ladino','Sinhalese':'Sinhala','Dialects':'Chinese dialects'}      # as most people write them
# The country of the broadcaster, not of the transmitter: Voice of America is American wherever it is sent from. "Clandestine" and "unidentified" are no countries.
NATION={'USA':'United States','ALS':'United States','G':'United Kingdom','B':'Brazil','KOR':'South Korea','KRE':'North Korea','TWN':'Taiwan','RUS':'Russia','CZE':'Czechia','CVA':'Vatican City','TCD':'Chad','HOL':'Netherlands','CLA':'','XUU':'','HWA':'United States','ISR':'Israel'}
# What kind of station it is. The schedule does not say; sorted by hand on 30 December 2026, by the beginning of the name. Whoever is not here is national or local.
GENRES=['Clandestine','International','Music and hobby','National and local','Religious','Time and weather']
KIND={'Clandestine':'Bayto Yiakl|Free North Korea|North Korea Reform|CMI Voice|Furusato no Kaze|Nippon no Kaze|Shiokaze|Iran International|Mizzima|Radio Dáp Lòi|Radio Mellat|Radio Payam|Radio Republica|Radio Zaman-e|Shan News|V.o.Oromo|Voice of Fano|Voice of Tibet|Radio Dabanga|Radio Tamazuj|Radio Zamaneh|IRRS Oromia|New Korea Hope|Unification Media|Sound of Hope|RBS V.o.Korean|Radio for Peace|Unknown Station',
'International':'Radio Kuwait|RAE Argentina|Kan, Israel|Arirang|Radio Free Asia|Ifrikya FM|China Radio International|Yunnan Radio International|Beibu Bay|CNR5 Cross|Voice of Strait|Voice of Jinling|China Huayi|Radio Habana|Radio Prague|Radio Exterior|Radio France International|BBC|AIR Akashvani|Voice of Indonesia|IRIB|NHK|Radio Ergo|KBS World|Voice of Korea|KCBS|RNZ|Radyo Pilipinas|Radio Romania|WRN Vsem|Radio Slovakia|Radio Ndarason|Voice of Turkey|Radio Taiwan|Radio Azadi|Radio Farda|Radio Liberty|Radio Marti|VoA|Voice of America|Voice of Vietnam',
'Music and hobby':'US Pirates|Scandinavian Weekend|SM Radio Dessau|welle370|Radio Joystick|RealMix|Radio Mi Amigo|Fyrryradio|Kinna|Indy Radio|AD149|FGKT|Music Wave|Pop Shop|Radio 567|Presidential|Rádio Cidade Oldies|Ballsmacker|Radio Northern Star|Rádio Ameixinha|IRTS|4DX|Bay Islands|Shortwave Australia|Radio Onda|Radio Augusta|Channel 292|Europa24|Radio DARC|Radio SE-TA2|Shortwave Radio Gold|World Music|Mystery for Joy|Radio Ambience|Radio Blacksmith|Roll FM|Radio Nova|AM Soft Rock|Radio Casanova|Radio Delta|Radio Europa|Radio Horizon|Radio Piepzender|SunDance|SuperClan|The Mighty KBC|IRRS Milano|R.Northern Europe|VoRW|WBCQ|WRMI',
'Religious':'Radio Sedaye|Radio YHWH|Estación 4940|WINB|WRNO|WBCQ World|KNLS|Reach Beyond|Rádio Voz Mission|Radio Mosoj|Bible Voice|Hope of Israel|Voice of Martyrs|Alcaravan|La Voz de tu|Radio Vaticana|Evang|HCJB|FEBC|Living Water|Gaweylon|ELWA|MWV|IBRA|Radio Gloria|Radio Logos|Radio Senda|R.Cultura Amauta|Adventist|Brother Stair|Follow the Bible|Hope Radio|PAB|PanAmerican|Trans World|WMLK|WTWW|WWCR|eBible',
'Time and weather':'DWD|WWV|BPM'}
def genre(n): return next((GENRES.index(g) for g,b in KIND.items() if any(n.startswith(x) for x in b.split('|'))),GENRES.index('National and local'))
P=Pool(); vec=lambda la,lo:[round(16384*v) for v in (math.cos(la*math.pi/180)*math.cos(lo*math.pi/180),math.cos(la*math.pi/180)*math.sin(lo*math.pi/180),math.sin(la*math.pi/180))]
rows=[]; S_at={}; S_out=[]; left=collections.Counter(); extra=collections.Counter(); gone=collections.Counter()
def clean(n): n=re.sub(r'\s*\(.*?\)','',n); n=re.sub(r',? (TN|FL|PA|ME|AL|MT)$','',n); return n.replace('Broadc.','Broadcasters').replace(' Int.',' International').replace(' Int,',' International').strip(' ,#')
for r in S:
    try: f=float(r[0]); a,b=r[1].split('-'); a,b=int(a[:2])*60+int(a[2:]),int(b[:2])*60+int(b[2:])
    except Exception: continue
    odd=next((k for k in ODD if r[4].startswith(k)),None)
    if not any(x<=f<=y for _,x,y in BANDS) and not (odd and f>2300): continue
    if not odd and not any(x<=f<=y for _,x,y in OFFICIAL):
        if NOBODYS.search(r[4]) and not re.match(r'BBC|CMI|FEBC|WINB|WRNO|WBCQ|WRMI|WMLK|WTWW|WWCR|KNLS|SM |FGKT|WWV|BPM|HLA',r[4]): left['between the bands: ships, aircraft, spies']+=1; continue
        extra[r[4]]+=1
    l=r[5].strip(); said=next((v for k,v in TIME.items() if l=='-TS' and r[4].startswith(k)),None)
    if said: r=r[:4]+[said[0]]+r[5:]; l=said[1]
    elif not l and r[4] in SPEAK: l=SPEAK[r[4]] or '?'
    elif odd: l='?'
    if l.startswith('-') or not l or (NEVER.search(r[4]) and not said) or round(f)==7906 or r[8].strip() in('8',) or r[8].strip().startswith('9') or re.search('USB|LSB',r[2]): left['not a broadcast']+=1; continue
    if r[8].strip()==OTHER: left['only in the other half of the year']+=1; continue
    if stale(r,f): left['not heard for two years']+=1; gone[clean(r[4])]+=1; continue
    r[4]=NAMES.get(re.sub(r'\s*\(.*?\)','',r[4]),r[4]); s=site(r); plan=when(r); paper=on_paper(r,f); left['registered, but not on the air yet (kept as "now and then")']+=paper
    if not plan: left['over, or only a reserve']+=1; continue
    if not s: left['place unknown']+=1; continue
    k=(s[0],s[2] or '',s[1])
    if k not in S_at: S_at[k]=len(S_out); S_out.append((vec(*s[1]),P.add(place(s[2])),s[0],round(s[1][0]*65536/360),round(s[1][1]*65536/360),zone(s[0],*s[1])))
    spoken=[next((v for k_,v in TONGUE.items() if LANG[x].startswith(k_)),LANG[x].strip()) for x in re.split('[,/]',l) if x in LANG]; spoken=[y for x in spoken for y in x.split(' and ')][:2]; lang=ODD[odd] if odd else ' and '.join(dict.fromkeys(spoken))
    for d,df,dt,rare in plan: rows.append((f,P.add(clean(r[4])[:40]),round(f*10)+NUDGE.get((round(f),clean(r[4])),0),d,a,b,df,dt,S_at[k],P.add(lang[:32]),P.add('' if odd else area(r[6])[:26]),r[3].strip(),tuple(dict.fromkeys(spoken)),2 if said else 24 if odd else int(rare or paper)))      # 24: 8 weird, 16 upper sideband
STATES='AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split(); STATE_NAMES='alabama alaska arizona arkansas california colorado connecticut delaware florida georgia hawaii idaho illinois indiana iowa kansas kentucky louisiana maine maryland massachusetts michigan minnesota mississippi missouri montana nebraska nevada hampshire jersey york carolina dakota ohio oklahoma oregon pennsylvania rhode tennessee texas utah vermont virginia washington wisconsin wyoming'.split()
def country(t,la,lo):                                               # "Heard in ...": owners write the place as they like
    t=re.sub(r'[^\x20-\x7e]','',t); w=re.findall(r'[A-Za-z]+',t); low=t.lower()
    if 15<la<72 and -170<lo<-52:
        if re.search(r'canada|ontario|quebec|alberta|british columbia|manitoba|saskatch|nova scotia|brunswick|newfoundland',low) or (la>49.5 and lo>-140): return 'Canada'
        if re.search(r'mexico(?!,? (nm|us))',low) and la<32.6 and 'new mexico' not in low: return 'Mexico'
        if la>24.4 or lo<-150 or 'usa' in low or any(x in STATE_NAMES for x in low.split()) : return 'the USA'
    for a,b in (('united kingdom|england|scotland|wales|\\buk\\b','the UK'),('netherlands|holland','the Netherlands'),('czech','Czechia'),('germany|deutschland','Germany'),('new zealand|\\bnz\\b','New Zealand'),('russia','Russia'),('hong kong','Hong Kong'),('south africa','South Africa')):
        if re.search(a,low): return b
    names=sorted({n for n in LAND.values() if len(n)>3},key=len,reverse=True); hit=next((n for n in names if n.lower() in low),None); last=t.split(',')[-1].strip(' .|-')
    return hit or (last if 3<len(last)<20 and last.replace(' ','').isalpha() else 'the distance')
rows.sort(key=lambda r:(r[0],r[4])); K=[]; raw=open(D+'kiwis.js',encoding='utf8',errors='replace').read(); H=Pool()
for k in json.loads(re.sub(r',\s*([\]}])',r'\1',raw[raw.index('['):raw.rindex(']')+1])):
    try: la,lo=(float(v) for v in k['gps'].strip('()').split(',')); u=urlparse(k['url']); snr=max(0,int(k.get('snr','0,0').split(',')[1])); lo_,hi=(int(v) for v in re.split('[-,]',k['bands'])[:2])
    except Exception: continue
    if k['status']!='active' or k['offline']!='no' or int(k.get('ext_api',-1))<1 or int(k['users_max'])<2 or u.scheme!='http' or not re.fullmatch(r'[A-Za-z0-9.\-]{4,60}',u.hostname or '') or lo_>3200000 or hi<21850000 or k.get('freq_offset','0.000')!='0.000': continue
    land=country(k['loc'],la,lo); K.append((snr,vec(la,lo),H.add(u.hostname),u.port or 8073,H.add(land),int(u.hostname.endswith('.proxy.kiwisdr.com'))))
# An owner who does not say which country, or only the town: that of the nearest receiver that does, if it is not far (it is only for the line "Connecting to ...")
name0=lambda a: H.b[a:H.b.index(0,a)].decode(); fine={n for n in LAND.values()}|{'the '+n for n in ('USA','UK','Netherlands','Philippines')}|{'Czechia','Korea','Isle of Man','Azores','Bonaire','New Zealand','Hong Kong','South Africa','Germany','Russia','Taiwan'}; known=[k for k in K if name0(k[4]) in fine]; far=lambda a,b: 6371*math.acos(max(-1,min(1,sum(x*y for x,y in zip(a,b))/16384**2)))
for i,k in enumerate(K):
    if name0(k[4]) not in fine: d,n=min((far(k[1],q[1]),name0(q[4])) for q in known); K[i]=k[:4]+(H.add(n if d<700 else 'an island'),)+k[5:]
try: SEEN=json.load(open(D+'status.json'))
except Exception: SEEN=[]
there={(h,p) for s_ in SEEN for h,p,a in s_['rx'] if a.get('offline')=='no' and int(a.get('ext_api') or 0)>0}      # and of those visited, the ones that gave sound at least once
tried={(h,p) for s_ in SEEN for h,p,a in s_['rx'] if 'why' in a and a['why']!='too_busy'}; there-=tried-{(h,p) for s_ in SEEN for h,p,a in s_['rx'] if 'sound' in a}; pool=H.b; name_=lambda a: pool[a:pool.index(0,a)].decode()
WITNESS['quiet']=[f'{name_(k[2])}:{k[3]}' for k in K if len(SEEN)>1 and not k[5] and (name_(k[2]),k[3]) not in there] if not ALONE else WITNESS['quiet']
if ALONE: SEEN=[1,1]; quiet=set(WITNESS['quiet']); there={(name_(k[2]),k[3]) for k in K if f'{name_(k[2])}:{k[3]}' not in quiet}      # a new receiver gets its chance: the radio notices by itself whether it answers
if len(SEEN)>1: n_=len(K); K=[k for k in K if k[5] or (name_(k[2]),k[3]) in there];      # those behind the relay stay: it is up or down for all of them, and the radio notices
if len(SEEN)>1: print(n_-len(K),'of',n_,'receivers left out: they did not answer in',len(SEEN),'rounds')
if len(SEEN)>1:                                                            # the pool of names again, without those that went
    H2=Pool(); K=[(a,b,H2.add(name_(h)),p,H2.add(name_(l)),q) for a,b,h,p,l,q in K]; H=H2
K.sort(key=lambda k:-k[0]); assert len(P.b)<65536 and len(H.b)<65536
c=lambda b:','.join(map(str,b)); o=open(os.devnull if ALONE else 'src/voyager/sw_table.c','w')
o.write('/* Generated by tools/make_shortwave.py. Do not edit. Schedule: EiBi (www.eibispace.de), season '+SEASON+'; checked against hfcc.org and the DX Guides of Tony Rogers (www.dxguides.info). Receivers: rx.linkfanel.net, 29 December 2026. */\n#define SW_BUILT_IN      /* here the names are the tables themselves; everywhere else what is in use: these, or fetched ones */\n#include "app.h"\n')
# what the lists are made from: each row's place in the alphabet of names, its country, its kind, its languages
W=lambda a: P.b[a:P.b.index(0,a)].decode(); fold=lambda t: unicodedata.normalize('NFD',t).encode('ascii','ignore').decode().lower().lstrip('#'); home=collections.defaultdict(collections.Counter)
for r in rows: home[r[1]][r[11]]+=1
nation={n:NATION.get(c.most_common(1)[0][0],LAND.get(c.most_common(1)[0][0],'')).replace(' *','').removeprefix('The ') for n,c in home.items()}; NATIONS=sorted({v for v in nation.values() if v},key=fold); TONGUES=sorted({x for r in rows for x in r[12] if x},key=fold)
ranks={n:i for i,n in enumerate(sorted(home,key=lambda n:fold(W(n))))}; MOST=288; assert ALONE or MOST==int(re.search(r'#define SW_NAMES_MOST (\d+)',open('src/voyager/app.h').read())[1]); assert len(ranks)<=MOST and max(len(NATIONS),len(TONGUES))<200,(len(ranks),len(TONGUES))
kinds={n:-1 if W(n) in ODD else genre(W(n)) for n in home}; more=[(ranks[r[1]],NATIONS.index(nation[r[1]])+1 if nation[r[1]] else 0,kinds[r[1]]+1,*[TONGUES.index(x)+1 for x in (r[12]+('','')) [:2] if x],0,0) for r in rows]; offs=lambda L:','.join(str(P.add(x)) for x in ['']+L); O=(offs(NATIONS),offs(TONGUES),offs(GENRES))
# World events: which words of a headline mean which place, and what in the schedule belongs to it: the country's own stations, then what is sent there, then what is sent in its languages. (name, words, country, areas, languages)
# Words are looked for whole, without accents and capitals; those in capitals only as they are ("US", not "us"). The first place of a headline counts; "-" in front of the name: only if there is no other.
PLACES=[l.split(';') for l in '''Cuba;cuba|cuban|cubans|havana;Cuba;Cuba;
Ukraine;ukraine|ukrainian|ukrainians|kyiv|kiev|zelensky|zelenskyy;;Ukraine;Ukrainian
Russia;russia|russian|russians|moscow|kremlin|putin;Russia;Russian Federation,Siberia;Russian
Taiwan;taiwan|taiwanese|taipei;Taiwan;Taiwan *;
Hong Kong;hong kong;Hong Kong;;Cantonese
Tibet;tibet|tibetan|tibetans|dalai lama;;Tibet;Tibetan
China;china|chinese|beijing|xi jinping;China;China;Mandarin
North Korea;north korea|north korean|north koreans|pyongyang|kim jong;North Korea;Korea;Korean
South Korea;south korea|south korean|south koreans|seoul|korea|korean;South Korea;Korea;Korean
Japan;japan|japanese|tokyo;Japan;Japan;Japanese
Mongolia;mongolia|mongolian;;Mongolia;Mongolian
Iran;iran|iranian|iranians|tehran|ayatollah;Iran;Iran;Persian
Israel;israel|israeli|israelis|netanyahu|tel aviv|jerusalem;Israel;;Hebrew
Gaza and the West Bank;gaza|palestinian|palestinians|hamas|west bank;;;Arabic
Lebanon;lebanon|lebanese|hezbollah|beirut;;;Arabic
Syria;syria|syrian|syrians|damascus;;;Arabic,Kurdish
Iraq;iraq|iraqi|iraqis|baghdad|kurdish|kurds;;;Arabic,Kurdish
Yemen;yemen|yemeni|houthi|houthis;;;Arabic
Saudi Arabia;saudi|riyadh;;;Arabic
Egypt;egypt|egyptian|egyptians|cairo;;Egypt;Arabic
Libya;libya|libyan;;;Arabic
Tunisia;tunisia|tunisian;;;Arabic
Morocco;morocco|moroccan;;;Arabic
Algeria;algeria|algerian;Algeria;;Arabic
Kuwait;kuwait;Kuwait;;Arabic
South Sudan;south sudan|south sudanese|juba;;South Sudan;Juba Arabic,Nuer
Sudan;sudan|sudanese|khartoum|darfur;;Sudan;Sudanese Arabic,Fur
Ethiopia;ethiopia|ethiopian|ethiopians|addis ababa|tigray;Ethiopia;Ethiopia;Amharic,Oromo,Tigrinya
Eritrea;eritrea|eritrean;Eritrea;;Tigrinya,Tigre
Somalia;somalia|somali|mogadishu|al-shabab;;;Somali
Kenya;kenya|kenyan|kenyans|nairobi;Kenya;;Swahili
Tanzania;tanzania|tanzanian;;;Swahili
Uganda;uganda|ugandan;;;Swahili
Rwanda and Burundi;rwanda|rwandan|burundi;;;Kinyarwanda
Congo;congo|congolese|kinshasa;;Democratic Republic of Con;Lingala
Nigeria;nigeria|nigerian|nigerians|lagos|abuja;;Nigeria;Hausa,Igbo,Yoruba
Niger;niger|niamey;;;Hausa
Mali;mali|malian|bamako;Mali;;Bambara
Chad;chad|chadian;Chad;;Kanuri
Liberia;liberia|liberian;Liberia;;
Ivory Coast;ivory coast|ivorian;Ivory Coast;;
Mozambique;mozambique|mozambican;;Mozambique;Makua,Lomwe
Angola;angola|angolan;;Angola;Umbundu,Kwanyama
Zimbabwe and Zambia;zimbabwe|zimbabwean|zambia|zambian;;South Africa;
South Africa;south africa|south african|south africans|johannesburg|cape town;;South Africa;
Madagascar;madagascar|malagasy;Madagascar;Madagascar;Malagasy
Afghanistan;afghanistan|afghan|afghans|kabul|taliban;;Afghanistan;Dari,Pashto
Pakistan;pakistan|pakistani|pakistanis|islamabad|karachi;;Pakistan;Urdu,Sindhi
India;india|indian|indians|delhi|mumbai|modi|kashmir;India;India;Hindi
Bangladesh;bangladesh|bangladeshi|dhaka;;;Bengali
Nepal;nepal|nepali|nepalese|kathmandu|everest;;Nepal;Nepali
Sri Lanka;sri lanka|sri lankan;;Sri Lanka;Sinhala,Tamil
Bhutan;bhutan;;Bhutan;Dzongkha
Myanmar;myanmar|burma|burmese|rohingya;Myanmar;Myanmar;Burmese,Rohingya
Thailand;thailand|thai|bangkok;;;Thai
Cambodia;cambodia|cambodian;;;Khmer
Laos;laos|laotian;;;Lao
Vietnam;vietnam|vietnamese|hanoi;Vietnam;;Vietnamese
Indonesia;indonesia|indonesian|indonesians|jakarta|bali|sumatra;Indonesia;Indonesia;Indonesian
Malaysia;malaysia|malaysian|kuala lumpur;Malaysia;Malaysia;Malay
Philippines;philippines|philippine|filipino|manila;Philippines;Philippines;Tagalog
Kazakhstan;kazakhstan|kazakh;;;Kazakh
Uzbekistan;uzbekistan|uzbek;;;Uzbek
Turkmenistan;turkmenistan;;;Turkmen
Tajikistan;tajikistan|tajik;;;Tajik
Kyrgyzstan;kyrgyzstan|kyrgyz;Kyrgyzstan;;Kyrgyz
Georgia;tbilisi|georgian;;the Caucasus;Georgian
Armenia;armenia|armenian;;;Armenian
Azerbaijan;azerbaijan|azerbaijani|baku;;;Azeri
Turkey;turkey|turkish|erdogan|istanbul|ankara;Turkey;;Turkish
Romania;romania|romanian|bucharest;Romania;;Romanian
Bulgaria;bulgaria|bulgarian;;;Bulgarian
Serbia;serbia|serbian|belgrade;;;Serbian
Croatia;croatia|croatian;;;Croatian
Hungary;hungary|hungarian|orban|budapest;;;Hungarian
Belarus;belarus|belarusian|lukashenko;;;Belarusian
Albania;albania|albanian;;;Albanian
Poland;poland|polish|warsaw;Poland;;Polish
Czechia;czech|czechia|prague;Czechia;;Czech
Slovakia;slovakia|slovak|slovakian;Slovakia;;Slovak
Germany;germany|german|germans|berlin|merz;Germany;;German
France;france|french|paris|macron;France;;French
Spain;spain|spanish|madrid|barcelona|canary islands;Spain;;
Italy;italy|italian|italians|rome|meloni;Italy;;Italian
Vatican City;vatican|pope;Vatican City;;
Switzerland;switzerland|swiss|geneva;Switzerland;;
Netherlands;netherlands|dutch|amsterdam;Netherlands;The Netherlands;Dutch
Belgium;belgium|belgian|brussels;Belgium;;
Denmark;denmark|danish|greenland|copenhagen;Denmark;;
Sweden;sweden|swedish|stockholm;Sweden;;
Norway;norway|norwegian|oslo;Norway;;
Finland;finland|finnish|helsinki;Finland;;Finnish
Brazil;brazil|brazilian|brazilians|lula|bolsonaro|rio de janeiro;Brazil;Brasil;
Peru;peru|peruvian|lima;Peru;Peru;Quechua
Colombia;colombia|colombian|bogota;Colombia;Colombia;
Venezuela;venezuela|venezuelan|venezuelans|caracas|maduro;;Venezuela;
Bolivia;bolivia|bolivian;Bolivia;Bolivia;
Ecuador;ecuador|ecuadorean|ecuadorian;Ecuador;;Shuar,Waodani
Argentina;argentina|argentine|argentinian|argentines|buenos aires|milei;Argentina;Argentina;
Mexico;mexico|mexican|mexicans;Mexico;Central America;
Haiti;haiti|haitian|haitians|port-au-prince;;Caribbean;Creole
Australia;australia|australian|australians|sydney|melbourne|bondi;Australia;Australia;
New Zealand;new zealand|auckland;New Zealand;;
Solomon Islands;solomon islands;Solomon Islands;Solomon Islands;
Vanuatu;vanuatu;Vanuatu;Vanuatu;
the Pacific;papua|fiji|tonga|samoa|kiribati|tuvalu|pacific island;New Zealand;Oceania;
Canada;canada|canadian|canadians|toronto|carney;Canada;;
-United Kingdom;UK|britain|british|london|england|scotland;United Kingdom;;
-United States;US|USA|america|american|americans|trump|vance|rubio|washington|white house|california|texas|florida|new york|hawaii|colorado;United States;North America;'''.split('\n')]
spot=lambda t: P.at.get(t) if t in P.at else None; plc=[]
for n_,wd,na,ar,la in PLACES:
    A=[P.at[x] for x in ar.split(',') if x and x in P.at]; T_=[TONGUES.index(x)+1 for x in la.split(',') if x and x in TONGUES]; miss=[x for x in ar.split(',') if x and x not in P.at]+[x for x in la.split(',') if x and x not in TONGUES]+([na] if na and na not in NATIONS else [])
    if miss: print('World events,',n_,'not in the schedule this season:',miss)
    N_=NATIONS.index(na)+1 if na in NATIONS else 0
    if N_ or A or T_: plc.append((P.add(n_.lstrip('-')),P.add(wd),N_,int(n_[0]=='-'),(A+[0,0])[:2],(T_+[0,0,0])[:3]))
assert len(plc)<256; o.write(f'const sw_place_t sw_places[] = {{{",".join("{%d,%d,%d,%d,{%d,%d},{%d,%d,%d}}"%(a,b,c_,d_,*e_,*f_) for a,b,c_,d_,e_,f_ in plc)}}};\nconst int sw_place_count = {len(plc)};\n'); print(len(plc),'places for the headlines')
for b,L in KIND.items():
    for x in L.split('|'):
        if not any(W(n).startswith(x) for n in home): print('no such station this season:',b,x)
o.write(f'const sw_more_t sw_more[] = {{{",".join("{%d,%d,%d,{%d,%d}}"%m[:5] for m in more)}}};\nconst uint16_t sw_nations[] = {{{O[0]}}}, sw_tongues[] = {{{O[1]}}}, sw_genres[] = {{{O[2]}}};\nconst int sw_nation_count = {len(NATIONS)}, sw_tongue_count = {len(TONGUES)}, sw_genre_count = {len(GENRES)}, sw_english = {TONGUES.index("English")+1};\n')
print(len(NATIONS),'countries:',', '.join(NATIONS)); print(len(TONGUES),'languages:',', '.join(TONGUES)); [print(' ',g+':',', '.join(sorted(W(n) for n in home if kinds[n]==i))) for i,g in enumerate(GENRES)]
ODDS=sorted(W(n) for n in home if kinds[n]<0); print('  Weirdness, all day:',', '.join(ODDS))
SPOTS={'Moscow':('RUS',55.6,37.9),'Khabarovsk':('RUS',48.5,135.1),'Warsaw':('POL',52.1,20.9),'Taipei':('TWN',25.0,121.4),'Pyongyang':('KRE',39.0,125.7),'Havana':('CUB',22.9,-82.4),'Cairo':('EGY',30.1,31.3),'Paris':('F',48.6,2.3)}; ZONES['EGY']='Africa/Cairo'
def spot(n):
    c_,la,lo=SPOTS[n]; k=('weird',n)
    if k not in S_at: S_at[k]=len(S_out); S_out.append((vec(la,lo),P.add(n),c_,round(la*65536/360),round(lo*65536/360),zone(c_,la,lo)))
    return S_at[k]
MOSCOW=('Moscow','Khabarovsk'); WARSAW=('Warsaw','Warsaw')          # the second one: for what priyom.org marks as sent to the Pacific or to East Asia
# id; name; what is heard; where from; for how many minutes, about. "?" stands for all others with that letter
WEIRD=[('E06','E06 English Man','Numbers in English',MOSCOW,12),('E07','E07 English Man','Numbers in English',MOSCOW,10),('E11','E11 Oblique','Numbers in English',WARSAW,10),('E17','E17 English Lady','Numbers in English',MOSCOW,12),('E25','E25 Rebeat','Numbers in English',('Cairo','Cairo'),20),
('S06','S06 Russian Man','Numbers in Russian',MOSCOW,12),('S07','S07 Russian Man','Numbers in Russian',MOSCOW,10),('S11','S11 Cherta','Numbers in Russian',WARSAW,10),('S25','S25 Russian Man','Numbers in Russian',MOSCOW,10),('G06','G06 German Lady','Numbers in German',MOSCOW,12),('G07','G07 German Lady','Numbers in German',MOSCOW,10),('V06','V06 Spanish Lady','Numbers in Spanish',MOSCOW,12),('V07','V07 Spanish Lady','Numbers in Spanish',MOSCOW,10),('V07f','V07 French Lady','Numbers in French',MOSCOW,10),
('V13','V13 New Star','Numbers in Chinese',('Taipei','Taipei'),30),('V23','V23 French Man','Numbers in French',MOSCOW,12),('V28','V28 The Parrot','Numbers in Korean',('Pyongyang','Pyongyang'),20),('HM01','HM01 Havana','Numbers and data',('Havana','Havana'),55),
('M01','M01 Russian Morse','Morse code',MOSCOW,12),('M12','M12 Russian Morse','Morse code',MOSCOW,12),('M14','M14 Russian Morse','Morse code',MOSCOW,12),('M23','M23 French Morse','Morse code',('Paris','Paris'),12),('F01','F01 Russian Teletype','Teletype',MOSCOW,8),('F03','F03 Polish Data','Data',WARSAW,8),('F06','F06 Russian Data','Data',MOSCOW,8),('F07','F07 Russian Data','Data',MOSCOW,8),('P03','P03 Polish Data','Data',WARSAW,8),('P07','P07 Russian Data','Data',MOSCOW,8),
('XPA','XPA Russian Tones','Tones',MOSCOW,8),('XPA2','XPA2 Russian Tones','Tones',MOSCOW,8),('XPB','XPB Russian Tones','Tones',MOSCOW,8),
('E?','English Numbers','Numbers in English',MOSCOW,10),('G?','German Numbers','Numbers in German',MOSCOW,10),('S?','Slavic Numbers','Numbers in Russian',MOSCOW,10),('V?','Foreign Numbers','Numbers',MOSCOW,10),('M?','Morse Station','Morse code',MOSCOW,10),('?','Unknown Station','Something odd',MOSCOW,8)]
weird=[(i,P.add(n_),P.add(w_),spot(a_),spot(b_),m_) for i,n_,w_,(a_,b_),m_ in WEIRD]; assert all(len(i)<6 for i,*_ in weird)
assert len(S_out)<256; o.write(f'const sw_weird_t sw_weirds[] = {{{",".join('{"%s",%d,%d,%d,%d,%d,0}'%w_ for w_ in weird)}}};\n'); o.write(f'const sw_row_t sw_rows[] = {{{",".join("{%d,%d,%d,%d,%d,%d,%d,%d,%d,{%d,%d,%d},%d}"%(n,a,b,df,dt,s,q,l,t,f&255,f>>8&255,f>>16,d) for _,n,f,d,a,b,df,dt,s,l,t,_,_,q in rows)}}};\nconst int sw_row_count = {len(rows)};\n')
o.write(f'const sw_receiver_t sw_receivers[] = {{{",".join("{{%d,%d,%d},%d,%d,%d,%d,%d}"%(*v,h,p,l,s,q) for s,v,h,p,l,q in K)}}};\nconst int sw_receiver_count = {len(K)};\n')
o.write(f'const char sw_words[] = {{{c(P.b)}}};\nconst char sw_hosts[] = {{{c(H.b)}}};\n')
o.write(f'const sw_site_t sw_sites[] = {{{",".join("{{%d,%d,%d},%d,%d,%d,%d}"%(*v,n,la,lo-65536 if lo>32767 else lo,q) for v,n,z,la,lo,q in S_out)}}};\n')
# ---- the same as one file, for the radio to fetch: a head of 64 bytes, then every table as it lies in memory. pack.c reads it, and turns away whatever does not fit.
try: BEFORE=int(open('version.txt').read().split()[2]) if ALONE else 0
except FileNotFoundError: BEFORE=0
SERIAL=max((TODAY.year*10000+TODAY.month*100+TODAY.day)*100+(int(sys.argv[1]) if len(sys.argv)>1 else 1),BEFORE+1); import struct,zlib      # it must grow, or no radio looks at it
s16=lambda v: v-65536 if v>32767 else v; B_=[b''.join(struct.pack('<3hHhhbx',*v,n,s16(la),s16(lo),q) for v,n,z,la,lo,q in S_out),b''.join(struct.pack('<5HBBHH4B',n,a,b,df,dt,s,q,l,t_,f&255,f>>8&255,f>>16,d) for _,n,f,d,a,b,df,dt,s,l,t_,_,_,q in rows),b''.join(struct.pack('<H4B',*m[:5]) for m in more),
    b''.join(struct.pack('<3hHHHBB',*v,h,p,l,s,q) for s,v,h,p,l,q in K),b''.join(struct.pack('<2H2B2H3Bx',a,b,c_,d_,*e_,*f_) for a,b,c_,d_,e_,f_ in plc),*[struct.pack(f'<{len(x.split(","))}H',*map(int,x.split(','))) for x in O],b''.join(struct.pack('<6s2H4B',i.encode(),n_,w_,a_,b_,m_,0) for i,n_,w_,a_,b_,m_ in weird),bytes(P.b),bytes(H.b)]
body=b''.join(b+bytes(-len(b)%4) for b in B_); ENDS=END.year*10000+END.month*100+END.day
head=struct.pack('<4sHHIII10HIII',b'BVSW',1,64,SERIAL,64+len(body),zlib.crc32(body),len(S_out),len(rows),len(K),len(plc),len(NATIONS),len(TONGUES),len(GENRES),len(weird),TONGUES.index('English')+1,0,len(P.b),len(H.b),ENDS); head+=bytes(64-len(head)); os.makedirs(OUT or '.',exist_ok=True)
open(OUT+'stations.bin','wb').write(head+body); open(OUT+'version.txt','w').write(f'BVSW 1 {SERIAL} {64+len(body)}\n'); print('stations.bin:',64+len(body),'bytes, number',SERIAL)
o.write(f'const sw_tables_t sw_built_in = {{ sw_sites, sw_rows, sw_more, sw_receivers, sw_places, sw_nations, sw_tongues, sw_genres, sw_weirds, sw_words, sw_hosts, {len(rows)}, {len(K)}, {len(plc)}, {len(NATIONS)}, {len(TONGUES)}, {len(GENRES)}, {len(weird)}, {TONGUES.index("English")+1}, {SERIAL}u }};\n')
o.close()
print(len(rows),'broadcasts,',len(S_out),'sites,',len(K),'receivers; words',len(P.b),'hosts',len(H.b),'bytes; left out',dict(left)); None if ALONE else json.dump(dict(season=SEASON,**{k:sorted(set(v)) for k,v in WITNESS.items()}),open(OUT+'witness.json','w',encoding='utf8'),ensure_ascii=False,indent=0); ALONE or json.dump(dict(rows=rows,words=P.b.decode(),sites=S_out,rx=K,hosts=H.b.decode()),open(D+'tables.json','w'))
names=lambda q: sorted({P.b[x[1]:P.b.index(0,x[1])].decode() for x in rows if x[13]==q}); print(len(ranks),'stations;',sum(x[13]==1 for x in rows),'broadcasts come and go:',names(1)); print('gone altogether:',[n for n in gone if n not in P.at])
print('sample:',[(P.b[r[1]:].split(b'\0')[0].decode(),r[0],P.b[r[9]:].split(b'\0')[0].decode(),P.b[r[10]:].split(b'\0')[0].decode(),P.b[S_out[r[8]][1]:].split(b'\0')[0].decode()) for r in rows[200:4200:330]]); miss=collections.Counter(r[6] for r in S if any(x<=float(r[0])<=y for _,x,y in BANDS) and not area(r[6])); print('areas without a name',miss.most_common(12)); print('languages without',collections.Counter(re.split('[,/]',r[5])[0] for r in S if r[5] and not r[5].startswith('-') and re.split('[,/]',r[5])[0] not in LANG).most_common(8))
