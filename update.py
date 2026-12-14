import os,json,re,html,urllib.parse,urllib.request,xml.etree.ElementTree as ET,datetime,email.utils,time
from pathlib import Path
TOPICS={
'載板市場':['ABF 載板 供需','FC-BGA substrate demand'],
'同業動態':['欣興 南電 景碩 載板 擴產'],
'客戶動態':['聯發科 NVIDIA Google Amazon AI 晶片 ASIC'],
'國際競爭':['イビデン 半導体パッケージ基板','新光電気工業 パッケージ基板','Samsung Electro Mechanics substrate AT&S'],
'技術趨勢':['CoWoS glass core substrate advanced packaging'],
'業務商機':['載板 設備投資 擴產 採購']}

def clean(s):
 s=re.sub('<[^>]*>',' ',html.unescape(s or ''))
 return re.sub(r'\s+',' ',s).strip()

def ai_summary(title,desc):
 key=os.getenv('OPENAI_API_KEY')
 if not key:return None
 try:
  payload=json.dumps({'model':os.getenv('OPENAI_MODEL','gpt-4o-mini'),'messages':[{'role':'system','content':'用繁體中文，依據提供的標題與摘要，撰寫不超過80字的客觀摘要，不可補充未提供的事實。只回傳摘要。'},{'role':'user','content':title+'\n'+desc}],'max_tokens':150}).encode()
  req=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=payload,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
  with urllib.request.urlopen(req,timeout=20) as r: return json.load(r)['choices'][0]['message']['content'].strip()
 except Exception as e:print('AI unavailable:',str(e)[:100]);return None

def getfeed(query,jp=False):
 params={'q':query,'hl':'ja' if jp else 'zh-TW','gl':'JP' if jp else 'TW','ceid':'JP:ja' if jp else 'TW:zh-Hant'}
 url='https://news.google.com/rss/search?'+urllib.parse.urlencode(params)
 req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; NewsDashboard/1.0)'})
 with urllib.request.urlopen(req,timeout=25) as r:root=ET.fromstring(r.read())
 result=[]
 for item in root.findall('.//channel/item')[:12]:
  text=lambda tag: item.findtext(tag,'')
  title=clean(text('title'));desc=clean(text('description'))
  link=text('link');pub=text('pubDate');source=item.findtext('source','Google News')
  try:dt=email.utils.parsedate_to_datetime(pub).astimezone(datetime.timezone.utc).isoformat()
  except:dt=''
  if title and link:result.append({'title':title,'description':desc[:500],'url':link,'source':source,'published':dt})
 return result

def main():
 items=[];seen=set()
 for category,queries in TOPICS.items():
  for q in queries:
   try:
    for it in getfeed(q,any(c in q for c in ['イビデン','新光電気'])):
     k=re.sub(r'\W','',it['title'].lower())[:70]
     if k in seen:continue
     seen.add(k);it['category']=category;items.append(it)
   except Exception as e:print('Feed failed',q,str(e)[:150])
   time.sleep(.2)
 items.sort(key=lambda x:x['published'],reverse=True)
 items=items[:80]
 for it in items[:20]:
  summ=ai_summary(it['title'],it['description'])
  it['summary']=summ or (it['description'][:140] or it['title'])
  it['summary_type']='AI' if summ else '來源摘錄'
 for it in items[20:]:it['summary']=it['description'][:140] or it['title'];it['summary_type']='來源摘錄'
 output={'updated_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'articles':items}
 Path('news.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
 print('Saved',len(items),'articles')
if __name__=='__main__':main()
