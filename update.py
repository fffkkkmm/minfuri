import os,json,urllib.request,urllib.parse,random,datetime,pathlib,time
root=pathlib.Path(__file__).parent/'data';root.mkdir(exist_ok=True)
def api(path,**params):
    url='https://api.themoviedb.org/3/'+path+'?'+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,headers={'Authorization':'Bearer '+os.environ['TMDB_TOKEN'],'accept':'application/json'})
    with urllib.request.urlopen(req,timeout=30) as r:return json.load(r)
def metadata(f):
    crew=api("movie/"+str(f["id"])+"/credits",language="en-US").get("crew",[])
    english=[c.get("name") or c.get("original_name") for c in crew if c.get("job")=="Director"]
    return dict(directors_en=english,original_title=f.get('original_title'),translations={t['iso_639_1']+'-'+t['iso_3166_1']:t['data']['title'] for t in f.get('translations',{}).get('translations',[]) if t.get('data',{}).get('title')},genre_ids=[g['id'] for g in f.get('genres',[])],vote_average=f.get("vote_average"),vote_count=f.get("vote_count",0),genres=[g['name'] for g in f.get('genres',[])],countries=[c['iso_3166_1'] for c in f.get('production_countries',[])],directors=[c['name'] for c in f.get('credits',{}).get('crew',[]) if c.get('job')=='Director'])
def details(id):
    return api('movie/'+str(id),language='ja-JP',append_to_response='watch/providers,credits,translations')
languages=api('configuration/languages')
langfile=root/'languages.json'
old=json.loads(langfile.read_text()) if langfile.exists() else {}
genres=old.get('genres',{})
for lang in languages:
    code=lang['iso_639_1']
    if code not in genres:
        try: genres[code]={str(g['id']):g['name'] for g in api('genre/movie/list',language=code)['genres']}
        except Exception as e: print('Genre fallback',code,e)
langfile.write_text(json.dumps({'languages':languages,'genres':genres},ensure_ascii=False),encoding='utf-8')
now=(datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))-datetime.timedelta(hours=9)).date()
slots=[(f'{h:02}:00',name,170) for h,name in zip(range(9,33,3),['朝の映画劇場','昼の映画劇場','午後の映画劇場','夕暮れの映画劇場','夜の映画劇場','深夜の映画劇場','真夜中の映画劇場','早朝の映画劇場'])]
# Snapshot old calendar-day schedules before rewriting any files.
old_days={p.stem:json.loads(p.read_text()) for p in root.glob('????-??-??.json')}
used={f['id'] for d in old_days.values() for f in d['films'] if 'id' in f}
for offset in range(-1,3):
    day=now+datetime.timedelta(days=offset);dest=root/f'{day}.json'
    existing=old_days.get(str(day),{})
    following=old_days.get(str(day+datetime.timedelta(days=1)),{})
    if offset==-1 and not existing:continue
    if existing.get('broadcast_start')==9:
        films_by_start={f['start']:f.copy() for f in existing['films']}
    else:
        films_by_start={f['start']:f.copy() for f in existing.get('films',[]) if int(f['start'][:2])>=9}
        if following.get('broadcast_start')!=9:
            for f in following.get('films',[]):
                h=int(f['start'][:2])
                if h<9:
                    start=f'{h+24:02}:00';films_by_start[start]={**f,'start':start}
    for f in films_by_start.values():
        if any(k not in f for k in ('genres','countries','directors','vote_average','vote_count','translations','genre_ids','original_title','directors_en')) and f.get('id'):
            f.update(metadata(details(f['id'])))
    missing=[slot for slot in slots if slot[0] not in films_by_start]
    if not missing:
        result={'broadcast_start':9,'films':[films_by_start[x[0]] for x in slots]}
        if result!=existing:dest.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        continue
    rng=random.Random(str(day));pool=[]
    params=dict(language='ja-JP',watch_region='JP',with_watch_providers=8,with_watch_monetization_types='flatrate',sort_by='popularity.desc',**{'vote_count.gte':20})
    first=api('discover/movie',page=1,**params)
    pages=list(range(1,min(first['total_pages'],40)+1));rng.shuffle(pages)
    for page in pages[:8]:pool.extend((first if page==1 else api('discover/movie',page=page,**params))['results'])
    rng.shuffle(pool);films=[]
    for item in pool:
        if item['id'] in used:continue
        start,slot,limit=missing[len(films)]
        f=details(item['id'])
        if not 0<(f.get('runtime') or 0)<=limit:continue
        if not any(p['provider_id']==8 for p in f.get('watch/providers',{}).get('results',{}).get('JP',{}).get('flatrate',[])):continue
        films.append(dict(id=f['id'],title=f['title'],year=f.get('release_date','')[:4],runtime=f['runtime'],poster=f.get('poster_path'),start=start,slot=slot,**metadata(f)));used.add(f['id'])
        if len(films)==len(missing):break
    if len(films)!=len(missing):raise RuntimeError('Not enough verified films')
    films_by_start.update({f['start']:f for f in films})
    dest.write_text(json.dumps({'broadcast_start':9,'films':[films_by_start[x[0]] for x in slots]},ensure_ascii=False,indent=2),encoding='utf-8')

# Retain yesterday through the day after tomorrow; the UI shows three days.
for path in root.glob("????-??-??.json"):
    try: date=datetime.date.fromisoformat(path.stem)
    except ValueError: continue
    if date < now-datetime.timedelta(days=1) or date > now+datetime.timedelta(days=2):
        path.unlink()
