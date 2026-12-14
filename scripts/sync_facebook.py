#!/usr/bin/env python3
"""PAQS Facebook -> News auto-publish. Needs env FB_PAGE_ID, FB_PAGE_TOKEN (GitHub secrets)."""
import os, json, urllib.request, urllib.parse, pathlib, re, sys
page=os.environ.get('FB_PAGE_ID'); token=os.environ.get('FB_PAGE_TOKEN')
if not page or not token:
    print('FB_PAGE_ID/FB_PAGE_TOKEN secret not set yet - skipping (no error)'); sys.exit(0)
fields='id,message,created_time,permalink_url,full_picture'
url=f"https://graph.facebook.com/v21.0/{page}/posts?fields={fields}&limit=20&access_token={urllib.parse.quote(token)}"
data=json.load(urllib.request.urlopen(url,timeout=30))
out=pathlib.Path('content/news'); out.mkdir(parents=True,exist_ok=True)
seen={p.stem for p in out.glob('fb-*.md')}
new=0
for post in data.get('data',[]):
    pid=post['id'].replace('_','-')
    if f'fb-{pid}' in seen or not post.get('message'): continue
    if 'member spotlight' in post['message'].lower(): continue
    title=post['message'].split('\n')[0][:90]
    md=f"---\ntitle: {json.dumps(title)}\ndate: {post['created_time'][:10]}\ncover: {post.get('full_picture','')}\nsource: {post.get('permalink_url','')}\n---\n\n{post['message']}\n"
    (out/f'fb-{pid}.md').write_text(md); new+=1
print(f'new posts: {new}')
