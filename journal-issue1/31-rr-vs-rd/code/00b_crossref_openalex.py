import json,urllib.request,urllib.parse,time,io,sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
Q=["risk difference risk ratio discordance meta-analysis statistical significance Cochrane",
"effect measure choice meta-analysis risk ratio risk difference empirical Cochrane",
"baseline risk dependence risk difference meta-analysis heterogeneity empirical",
"odds ratio portability risk ratio risk difference Cochrane meta-analyses",
"conclusions depend on effect measure binary outcome meta-analysis"]
for q in Q:
    print('\nCROSSREF:',q)
    try:
        u='https://api.crossref.org/works?rows=8&select=DOI,title,issued,container-title&filter=from-pub-date:2000&query.bibliographic='+urllib.parse.quote(q)
        r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'meta-research-script (mailto:none@example.org)'}),timeout=40))
        for it in r['message']['items']: print('  ',it['DOI'],'|',(it.get('title') or [''])[0][:100],'|',it['issued']['date-parts'][0][0])
    except Exception as e: print('ERR',e)
    time.sleep(1)
    print('OPENALEX:',q)
    try:
        u='https://api.openalex.org/works?per-page=8&select=doi,title,publication_year&search='+urllib.parse.quote(q)
        r=json.load(urllib.request.urlopen(u,timeout=40))
        for it in r['results']: print('  ',it['doi'],'|',(it['title'] or '')[:100],'|',it['publication_year'])
    except Exception as e: print('ERR',e)
    time.sleep(1)
