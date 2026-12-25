import re,json,time,html,datetime,os,urllib.request,urllib.error
KEY=re.compile(r"\b(security (guards?|officers?|services?|patrols?)|guard services?|unarmed|armed security)\b",re.I)
LOCAL=re.compile(r"Orangeburg|Summerville|Columbia|Dorchester|Richland|Lexington|Cayce|Blythewood|Ladson",re.I)
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"SignalLeadDesk/1.0 (weekly bid check)"})
    return urllib.request.urlopen(req,timeout=30).read().decode("utf-8","replace")
def field(t,name):
    m=re.search(name+r":\s*\n?\s*([^\n]+)",t); return m.group(1).strip() if m else ""
def parse(page,url):
    t=html.unescape(re.sub(r"<[^>]+>","\n",re.sub(r"(?s)<(script|style).*?</\1>","",page)))
    t=re.sub(r"\n\s*\n+","\n",t)
    title=field(t,"Title")
    if not title: return None
    due=re.search(r"[A-Z][a-z]+ \d{1,2}, \d{4}",field(t,"Due Date"))
    return {"title":title,"agency":field(t,"Purchasing Agent/Entity"),"due":due.group(0) if due else "",
            "url":url,"local":bool(LOCAL.search(t)),"match":bool(KEY.search(t[t.find("Title:"):][:1500]))}
def main():
    old={"last":71000,"bids":[]}
    try: old=json.loads(get(os.environ["SITE"].rstrip("/")+"/bids.json"))
    except Exception: pass
    n=max(69000,old["last"]-2500); last=n; miss=seen=0; found={}
    while miss<150:
        url=f"https://scbo.sc.gov/printad?a={n}"
        try: ad=parse(get(url),url)
        except Exception: ad=None
        if ad:
            miss=0; seen+=1; last=n
            if ad.pop("match"): found[(ad["title"],ad["agency"])]=ad
        else: miss+=1
        n+=1; time.sleep(0.4)
    if not seen: raise SystemExit("No notices could be read. The state site may have changed.")
    bids=sorted(found.values(),key=lambda x:(not x["local"],x["due"]))
    json.dump({"checked":datetime.date.today().strftime("%B %d, %Y"),"last":last,"bids":bids},open("bids.json","w"))
    print(seen,"notices read,",len(bids),"security notices")
if __name__=="__main__": main()
