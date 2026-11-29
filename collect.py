"""Seller Radar: bounded daily RSS snapshot. No access-control bypass."""
import datetime as dt
import email.utils
import json
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path

MAX_FEED_BYTES = 16 * 1024 * 1024
LOOKBACK_DAYS = 7
MAX_NEW_PER_SOURCE = 100

ROOT = Path(__file__).resolve().parent
UTC = dt.timezone.utc
def canon(url):
    x=urllib.parse.urlsplit(url)
    if x.scheme not in ("https","http") or not x.netloc or x.username or x.password:
        return ""
    q=urllib.parse.urlencode([(k,v) for k,v in urllib.parse.parse_qsl(x.query,keep_blank_values=True) if not k.lower().startswith("utm_")])
    return urllib.parse.urlunsplit((x.scheme,x.netloc,x.path.rstrip("/") or "/",q,""))
def published(value):
    if not value: return ""
    try:
        d=email.utils.parsedate_to_datetime(value)
    except (TypeError,ValueError,OverflowError):
        try: d=dt.datetime.fromisoformat(value.replace("Z","+00:00"))
        except ValueError: return ""
    if d is None: return ""
    if d.tzinfo is None: d=d.replace(tzinfo=UTC)
    return d.astimezone(UTC).isoformat()
def tag(node):
    return node.tag.rsplit("}",1)[-1]
def field(node,*names):
    for name in names:
        for child in node:
            if tag(child)==name and child.text: return child.text.strip()
    return ""
def link(node,base):
    for child in node:
        if tag(child)=="link" and child.get("rel","alternate")=="alternate":
            u=canon(urllib.parse.urljoin(base,child.get("href") or child.text or ""))
            if u: return u
    return ""
def parse(data,base):
    if b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper():
        raise ValueError("DTD/entity declarations not allowed")
    root=ET.fromstring(data)
    for n in root.iter():
        if tag(n) not in ("item","entry"): continue
        title=field(n,"title"); url=link(n,base)
        if title and url:
            yield title,url,published(field(n,"pubDate","published","date","updated"))
def run():
    now=dt.datetime.now(UTC).isoformat()
    sources=json.loads((ROOT/"sources.json").read_text(encoding="utf-8"))
    dest=ROOT/"data.json"
    old=json.loads(dest.read_text(encoding="utf-8"))
    items={(canon(x["url"]),x.get("external_id","")):x for x in old["items"] if canon(x["url"])}
    results=[]
    for s in sources:
        if s["kind"]!="rss" or not s.get("enabled"):
            results.append({"source":s["id"],"status":"待授权/审核导入" if s["kind"]=="manual" else "未启用","added":0})
            continue
        added=0
        try:
            req=urllib.request.Request(s["feed"],headers={"User-Agent":"SellerRadar/0.2 (public RSS reader)","Accept":"application/rss+xml, application/atom+xml, application/xml, text/xml"})
            with urllib.request.urlopen(req,timeout=25) as f:
                raw=f.read(MAX_FEED_BYTES+1)
                if len(raw)>MAX_FEED_BYTES: raise ValueError("feed exceeds 16MiB limit")
                parsed=list(parse(raw,f.geturl()))
            if not parsed: raise ValueError("no entries matched")
            cutoff=dt.datetime.now(UTC)-dt.timedelta(days=LOOKBACK_DAYS)
            recent=[(title,url,date) for title,url,date in parsed if date and cutoff<=dt.datetime.fromisoformat(date)<=dt.datetime.now(UTC)+dt.timedelta(hours=1)]
            recent.sort(key=lambda x:x[2], reverse=True)
            for title,url,date in recent[:MAX_NEW_PER_SOURCE]:
                key=(url,"")
                if key in items: continue
                items[key]={"source":s["id"],"title":title,"original_title":title,"url":url,"published":date,"kind":s.get("record_kind","官方公告"),"summary":"公开 RSS 标题级记录，非正文级卖家原声；请回到原文核实。","evidence":"title_only","quote":"","translation":"","collected":now,"snapshot":False}
                added+=1
            results.append({"source":s["id"],"status":"成功","scanned":len(parsed),"eligible":len(recent),"added":added})
        except Exception as e:
            results.append({"source":s["id"],"status":"失败","error":str(e)[:300],"added":added})
    obj={"items":list(items.values()),"sources":sources,"run":{"at":now,"results":results}}
    temp=dest.with_suffix(".tmp")
    temp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    temp.replace(dest)
    print(json.dumps(obj["run"],ensure_ascii=False))
if __name__=="__main__": run()
