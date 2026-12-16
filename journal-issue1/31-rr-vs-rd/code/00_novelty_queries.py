import json,urllib.request,urllib.parse,time,io,sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
Q=["risk difference risk ratio odds ratio heterogeneity meta-analysis",
"choice of effect measure binary outcomes meta-analysis heterogeneity",
"relative risk versus risk difference baseline risk dependence meta-analysis",
"collapsibility odds ratio risk ratio meta-analysis Cochrane reviews",
"empirical comparison risk difference risk ratio Cochrane meta-analyses",
"summary statistic selection binary outcomes meta-analysis consistency",
"risk difference heterogeneity larger than risk ratio systematic reviews",
"effect measure choice discordance statistical significance risk ratio risk difference",
"number needed to treat derived from meta-analysis relative risk baseline risk",
"Cochrane Database of Systematic Reviews binary outcomes effect measure comparison large sample",
"portability of effect measures baseline risk meta-analysis",
"odds ratio risk ratio risk difference sign discordance meta-analysis",
"Deeks issues in the selection of a summary statistic for meta-analysis of clinical trials with binary outcomes",
"Engels comparative evaluation of statistical methods for combining risk difference odds ratio relative risk",
"Furukawa heterogeneity of relative risk odds ratio risk difference meta-analysis",
"Smeeth numbers needed to treat derived from meta-analyses sometimes informative usually misleading",
"Sinclair Bracken clinically useful measures of effect in binary analyses of randomized trials",
"Xiao questionable utility of the relative risk in clinical research",
"pitfalls of using the risk ratio in meta-analysis",
"risk difference meta-analysis rare events instability",
"meta-epidemiological study effect measure risk ratio risk difference statistical significance",
"relative effect measures more homogeneous than absolute meta-analysis empirical",
"clinical importance threshold risk difference risk ratio meta-analysis conclusions differ",
"baseline risk control group risk meta-regression Cochrane empirical treatment effect",
"Cochrane Handbook choosing effect measure risk ratio risk difference",
"heterogeneity I2 differs by effect measure risk ratio risk difference odds ratio",
"modelling baseline risk meta-analysis risk difference transportability",
"odds ratio non-collapsibility meta-analysis causal pooled effect heterogeneity",
"GRADE absolute effect risk difference derived from relative risk assumed control risk",
"meta-analysis risk difference versus relative risk 2023 2024 2025 empirical"]
for q in Q:
    try:
        r=json.load(urllib.request.urlopen('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=6&sort=relevance&term='+urllib.parse.quote(q),timeout=30))['esearchresult']
        ids=r['idlist']; print('\nQ:',q,'| count',r['count'])
        if ids:
            d=json.load(urllib.request.urlopen('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id='+','.join(ids),timeout=30))['result']
            for i in ids: print('  ',i,d[i]['title'][:110],'|',d[i]['source'],d[i]['pubdate'][:4])
    except Exception as e: print('ERR',q,e)
    time.sleep(0.5)
