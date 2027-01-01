"""Tell Bing (through IndexNow) that the pages in sitemap.xml changed. Run after a deploy is live."""
import json, re, urllib.request
from pathlib import Path

KEY = '85609ac8777853631ab3f8e888ccd257'
HOST = 'futurerealmdigital.com'
urls = re.findall(r'<loc>(.*?)</loc>', (Path(__file__).resolve().parent.parent / 'sitemap.xml').read_text())
data = json.dumps({'host': HOST, 'key': KEY, 'keyLocation': f'https://{HOST}/{KEY}.txt', 'urlList': urls}).encode()
req = urllib.request.Request('https://api.indexnow.org/indexnow', data, {'Content-Type': 'application/json; charset=utf-8'})
print(urllib.request.urlopen(req, timeout=30).status, len(urls), 'pages sent')
