"""Looks at a new list before anybody can fetch it: is everything in it inside its bounds, as the radio will ask again (pack.c), and is it still a list of about the same size? Anything odd ends the run, and the published one stays.
usage: check.py <new.bin> <old.bin>        ends with 0: publish it; 3: nothing new in it; 1: something is wrong"""
import struct,sys,zlib
HEAD='<4sHHIII10HIII'
def take(p):
    b=open(p,'rb').read(); f=struct.unpack_from(HEAD,b); magic,form,head,serial,size,crc,sites,rows,rx,places,nations,tongues,genres,weirds,english,_,words,hosts,ends=f; at=64; part=[]
    assert (magic,form,head,size)==(b'BVSW',1,64,len(b)) and zlib.crc32(b[64:])==crc,'the head does not fit'
    for n in (sites*14,rows*20,rows*6,rx*14,places*14,nations*2+2,tongues*2+2,genres*2+2,weirds*14,words,hosts): part.append(b[at:at+n]); at+=(n+3)&~3
    assert at==len(b),'the parts do not fit'; each=lambda i,fmt: struct.iter_unpack(fmt,part[i]); W,H=part[9],part[10]; assert not W[0] and not W[-1] and not H[-1] and words<65536 and hosts<65536
    assert 0<sites<=256 and 0<rows<=0x2000 and 0<rx<=4000 and places<=250 and 0<nations<=79 and 0<tongues<=199 and 0<genres<=30 and 0<weirds<=100 and 0<english<=tongues,'too many of something'
    assert all(r[3]<words and -56<r[6]<60 for r in each(0,'<3hHhhbx')),'a site'; assert all(r[0]<words and r[7]<words and r[8]<words and r[5]<sites and r[1]<1440 and r[2]<=1440 and r[3]<416 and r[4]<416 and r[12]<128 for r in each(1,'<5HBBHH4B')),'a broadcast'
    assert all(r[0]<288 and r[1]<=nations and r[2]<=genres and r[3]<=tongues and r[4]<=tongues for r in each(2,'<H4B')),'a row'; assert all(r[3]<hosts and r[5]<hosts for r in each(3,'<3hHHHBB')),'a receiver'; assert all(r[0]<words and r[1]<words for r in each(4,'<2H2B2H3Bx')),'a place'
    assert all(x[0]<words for i in (5,6,7) for x in each(i,'<H')),'a word'; L=list(each(8,'<6s2H4B')); assert all(r[1]<words and r[2]<words and r[3]<sites and r[4]<sites and r[0][5]==0 and r[5] for r in L) and L[-1][0][:2]==b'?\0','a number station'
    name=lambda o: W[o:W.index(b'\0',o)].decode(); return dict(serial=serial,rows=rows,receivers=rx,names={name(r[0]) for r in each(1,'<5HBBHH4B')},languages=tongues,body=b[64:])
new,old=take(sys.argv[1]),take(sys.argv[2]); came,went=sorted(new['names']-old['names']),sorted(old['names']-new['names']); print({k:(old[k],new[k]) for k in ('serial','rows','receivers','languages')},'stations',len(old['names']),'->',len(new['names'])); print('came:',', '.join(came) or '-'); print('went:',', '.join(went) or '-')
if new['body']==old['body']: print('nothing new'); sys.exit(3)
assert new['serial']>old['serial'],'the number must grow'
for k,least in (('rows',.7),('receivers',.6)): assert least<new[k]/old[k]<1.6,(k,'has changed too much',old[k],new[k])
assert len(new['names'])>=180 and len(went)<60 and {'BBC','Radio Romania International','China Radio International','WRMI Radio Miami International'}<=new['names'],'well-known stations are missing'; print('good')
