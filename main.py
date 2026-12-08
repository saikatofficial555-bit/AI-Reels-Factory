import os,json,subprocess,math,random,wave,struct,datetime,time,base64,xml.etree.ElementTree as ET
from pathlib import Path
import requests
OUT=Path('output'); OUT.mkdir(exist_ok=True); Path('public').mkdir(exist_ok=True)
def run(*args): subprocess.run(args,check=True)
def required(k):
 v=os.getenv(k); assert v, f'Missing {k}'; return v
def checked(r):
 if not r.ok: raise RuntimeError(f'API HTTP {r.status_code}: {r.text[:350]}')
 return r
def trends():
 try:
  r=requests.get('https://trends.google.com/trending/rss?geo=IN',timeout=15);r.raise_for_status();return [e.text for e in ET.fromstring(r.content).findall('.//item/title')][:12]
 except Exception:return []
SETTINGS=['bedroom','office','street','kitchen','shop','bus','park','digital','desk','cafe','living','studio']
CATEGORIES = [
 ('Business Secrets','Everyday pricing, packaging, marketing and consumer choices; explain the mechanism without inventing motives.'),
 ('Human Psychology','Relatable memory, attention, habits or social behavior; avoid diagnoses and universal claims.'),
 ('Mind-Blowing Science','Real science or clearly labeled thought experiments; distinguish speculation from established facts.'),
 ('Funny Daily Life','Indian everyday comedy with a believable problem, escalation and a clever practical payoff.'),
 ('Mystery & Facts','Documented natural or historical curiosities; distinguish evidence from unresolved questions.')]
def script():
 slot=os.getenv('SLOT','manual'); day=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).date().toordinal()
 if slot in ('30 6 * * *','30 13 * * *'): idx=(day*2+int(slot.startswith('30 13')))%len(CATEGORIES)
 else: idx=random.Random(slot).randrange(len(CATEGORIES)) if slot!='manual' else random.randrange(len(CATEGORIES))
 category,brief=CATEGORIES[idx]; model=os.getenv('GEMINI_MODEL') or 'gemini-2.5-flash-lite'
 prompt=f"""You are a professional Indian Hindi comedy and documentary short-film writer and director.
 CATEGORY: {category}. Editorial brief: {brief}. Unique creative seed: {slot}, {day}.
 Invent three distinct premises privately and choose the most surprising, visually demonstrable and credible one. Avoid generic phone-speed, alarm-clock and motivational advice stories. Start in the middle of a specific incident with a surprising question or action, never greetings or 'kya aap jaante hain'. Follow one protagonist or central object throughout. Scenes 1-2 hook and stakes; 3-5 escalating incident with concrete details and natural dialogue; 6-8 reveal or visual demonstration; 9-10 earned twist, explanation or funny callback. No forced CTA, filler, repeated lines, fake statistics, fake quotes or sensational unsupported claims. If uncertain about a fact, choose a better established premise. Fictional examples and hypothetical scenarios must be clear from narration. No claim that facts have been independently verified.
 Write colloquial spoken Hindi in Roman Latin letters only, natural Hinglish where appropriate. Sound like an energetic Indian short-video storyteller talking to a friend, not a lecturer. Open with a concrete shock, funny contradiction or urgent dialogue in the first five words. Use short punchy clauses, conversational reactions, occasional rhetorical questions, suspenseful ellipses and exclamation marks only where natural. Alternate tension and relief. Include a believable comic exchange or witty observation when appropriate, but do not force comedy into serious topics. Avoid repetitive Bhai, Dosto, generic hooks and excessive shouting. End with a specific payoff or callback. Spell numbers as spoken Roman Hindi words. Do not insert stage directions or bracketed audio tags into text. Exactly 10 scenes, 80-110 spoken words total, each 5-13 words. Keep each line easy to speak and subtitle. Use punctuation for delivery. Every scene must advance the same story and have a meaningful visual 
 Return JSON object title, caption (Instagram caption), scenes array. Each scene: text (ASCII Roman Hindi exactly what narrator says), popup, setting (one of {SETTINGS}), action (walk, react, phone, point, think, celebrate), prop (phone, clock, money, bulb, battery, warning, check, message, laptop, bag), shot (wide, close, detail, duo), mood (happy, worried, surprised, angry), transition (wipe, zoom, glitch, cut)."""
 def generate(p):
  models=list(dict.fromkeys([model]+[m.strip() for m in os.getenv('GEMINI_FALLBACK_MODELS','gemini-2.5-flash,gemini-2.5-flash-lite').split(',') if m.strip()]))
  key=required('GEMINI_API_KEY')
  last='unknown error'
  for candidate in models:
   for attempt in range(5):
    try:
     r=requests.post(f'https://generativelanguage.googleapis.com/v1beta/models/{candidate}:generateContent',headers={'x-goog-api-key':key},json={'contents':[{'parts':[{'text':p}]}],'generationConfig':{'responseMimeType':'application/json'}},timeout=90)
    except (requests.Timeout,requests.ConnectionError) as exc:
     last=type(exc).__name__
    else:
     if r.ok:
      try:
       return json.loads(r.json()['candidates'][0]['content']['parts'][0]['text'])
      except (ValueError,KeyError,IndexError,TypeError):
       last='Invalid Gemini response'
     elif r.status_code in (404,):
      last=f'HTTP {r.status_code}'
      break
     elif r.status_code in (408,429,500,502,503,504):
      last=f'HTTP {r.status_code}'
     else:
      raise RuntimeError(f'Gemini HTTP {r.status_code}; check configuration')
    if attempt<4:
     delay=15*(2**attempt)+random.uniform(0,3)
     print(f'Gemini {candidate}: {last}; retry in {delay:.0f}s',flush=True)
     time.sleep(delay)
   print(f'Gemini {candidate} unavailable; trying next configured model',flush=True)
  raise RuntimeError(f'All configured Gemini models failed: {last}')
 d=generate(prompt)
 draft=d
 try:
  d=generate(prompt+'\nEdit the following draft into a stronger final story. Fix weak hook, generic wording, unsupported claims, disconnected scenes, and weak ending. Return the complete revised JSON only. Draft: '+json.dumps(d,ensure_ascii=True))
 except RuntimeError as exc:
  print(f'Editorial pass failed; validating original draft: {exc}',flush=True)
  d=draft
 assert isinstance(d.get('title'),str) and isinstance(d.get('caption'),str) and len(d['scenes'])==10
 allowed={'action':['walk','react','phone','point','think','celebrate'],'prop':['phone','clock','money','bulb','battery','warning','check','message','laptop','bag'],'shot':['wide','close','detail','duo'],'mood':['happy','worried','surprised','angry'],'transition':['wipe','zoom','glitch','cut']}
 for i,s in enumerate(d['scenes']):
  s['text']=' '.join(s['text'].split()); assert s['text'].isascii() and 3<=len(s['text'].split())<=15
  if s.get('setting') not in SETTINGS:s['setting']=SETTINGS[i%len(SETTINGS)]
  for key,values in allowed.items():
   if s.get(key) not in values:s[key]=values[i%len(values)]
  s['popup']=str(s.get('popup','WOW'))[:24]
 assert 65<=sum(len(s['text'].split()) for s in d['scenes'])<=125
 assert sum(len(s['text']) for s in d['scenes'])<=1000
 d['category']=category
 return d
def voice(d):
 import re
 text=' '.join(s['text'] for s in d['scenes']); vid=required('ELEVENLABS_VOICE_ID'); model=os.getenv('ELEVENLABS_MODEL') or 'eleven_v3'
 r=checked(requests.post(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps',headers={'xi-api-key':required('ELEVENLABS_API_KEY')},json={'text':text,'model_id':model,'language_code':'hi','voice_settings':{'stability':0.0} if model=='eleven_v3' else {'stability':0.35,'similarity_boost':0.75,'style':0.35} if model=='eleven_multilingual_v2' else {'stability':0.35,'similarity_boost':0.75}},timeout=120)).json()
 Path('public/voice.mp3').write_bytes(base64.b64decode(r['audio_base64'])); a=r.get('alignment'); assert a and ''.join(a['characters'])==text,'Alignment mismatch; no inaccurate subtitles generated'
 starts=a['character_start_times_seconds']; ends=a['character_end_times_seconds']; pos=0; prev=0
 duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1','public/voice.mp3']))
 for i,s in enumerate(d['scenes']):
  line=s['text']; end=pos+len(line); boundary=round((starts[end+1] if i<len(d['scenes'])-1 else duration)*30); s['frames']=max(1,boundary-prev); s['words']=[]
  for m in re.finditer(r'\S+',line):s['words'].append({'text':m.group(),'start':max(0,starts[pos+m.start()]-prev/30),'end':max(0,ends[pos+m.end()-1]-prev/30)})
  prev+=s['frames'];pos=end+1
 d['frames']=prev

def music():
 rng=random.Random(5)
 for name,seconds in [('music',8),('pop',.22),('whoosh',.32),('glitch',.19)]:
  with wave.open('public/'+name+'.wav','wb') as w:
