"""Appends today's public view counts to data/views.csv. Uses the channel's public feed: no key, no login."""
import urllib.request,xml.etree.ElementTree as X,csv,datetime,os
C='UCOB9vKN6zVRjM9Z0LYwNnaA';N={'a':'http://www.w3.org/2005/Atom','y':'http://www.youtube.com/xml/schemas/2015','m':'http://search.yahoo.com/mrss/'}
q=urllib.request.Request(f'https://www.youtube.com/feeds/videos.xml?channel_id={C}',headers={'User-Agent':'Mozilla/5.0'});r=X.fromstring(urllib.request.urlopen(q,timeout=30).read())
os.makedirs('data',exist_ok=True);f='data/views.csv';new=not os.path.exists(f);t=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ');n=0
with open(f,'a',newline='') as o:
    w=csv.writer(o)
    if new:w.writerow(['checked_utc','video_id','title','published','views','likes'])
    for e in r.findall('a:entry',N):
        s=e.find('.//m:statistics',N);k=e.find('.//m:starRating',N);w.writerow([t,e.findtext('y:videoId',namespaces=N),e.findtext('a:title',namespaces=N),e.findtext('a:published',namespaces=N),s.get('views') if s is not None else '',k.get('count') if k is not None else '']);n+=1
print(n,'videos logged')
