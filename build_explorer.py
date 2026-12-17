#!/usr/bin/env python3
"""Build a standalone study page from the annual Taiwan MOF CSV. Python 3; no dependencies."""
import csv, json, sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 build_explorer.py ANNUAL.csv OUTPUT.html")
    path, output = map(Path, sys.argv[1:])
    with path.open(encoding='utf-8-sig', newline='') as stream:
        data = []
        for x in csv.DictReader(stream):
            amt=x['exports_usd_thousands'].strip()
            dest=x['destination'].strip()
            if dest in ('U.S.A.','USA','United States of America'): dest='United States'
            if dest in ('Total','World','World total','World Total','Worldwide'): dest='World total'
            if dest in ('Korea','Republic of Korea','South Korea'): dest='South Korea'
            if dest in ('Viet Nam','Vietnam'): dest='Vietnam'
            y=int(x['year'])
            url=x.get('source_url') or x.get('source_pdf')
            p=urlparse(url)
            assert p.scheme=='https' and p.hostname=='service.mof.gov.tw', url
            data.append([y,dest,int(amt) if amt else None,url])
    keys=Counter((y,d) for y,d,*_ in data)
    assert data and max(keys.values())==1
    years=sorted({r[0] for r in data})
    assert years==list(range(years[0],years[-1]+1)), 'Missing annual table'
    totals={y:v for y,d,v,_ in data if d=='World total'}
    assert sorted(totals)==years and all(totals.values())
    for y in years:
        observed=[r[2] for r in data if r[0]==y and r[1]!='World total']
        assert all(v is None or 0<=v<=totals[y] for v in observed)
        assert any(r[0]==y and r[1]=='United States' and r[2] is not None for r in data)
    data.sort(key=lambda row:(row[0],row[1]))
    meta={"@context":"https://schema.org","@type":"Dataset","name":f"Taiwan's Electronic Integrated Circuit Exports by Recorded Destination, {years[0]}–{years[-1]}","description":"Annual recorded export values and destination shares for Taiwan electronic integrated circuits, from December cumulative Ministry of Finance Trade Table 8. U.S. dollars at current prices. Includes a by-destination filter, data table, and links to the official source tables.","url":"https://moyanovo.github.io/taiwan-semiconductor-trade/explore.html","creator":{"@type":"Person","name":"Moyan Huang","sameAs":"https://orcid.org/0009-0004-4487-7231"},"isBasedOn":sorted({row[3] for row in data}),"citation":"https://doi.org/10.1051/shsconf/202522504026","temporalCoverage":f"{years[0]}-01-01/{years[-1]}-12-31","isAccessibleForFree":True,"distribution":{"@type":"DataDownload","encodingFormat":"text/csv","contentUrl":"https://moyanovo.github.io/taiwan-semiconductor-trade/taiwan-ic-exports-annual.csv"}}
    columns=('year','destination','exports_usd_thousands','share_of_world_percent','source_url')
    csv_out=output.with_name('taiwan-ic-exports-annual.csv')
    with csv_out.open('w',encoding='utf-8',newline='') as w:
        cw=csv.writer(w)
        cw.writerow(columns)
        cw.writerows((y,d,'' if v is None else v,'' if v is None else f'{100*v/totals[y]:.8f}',u) for y,d,v,u in data)
    html=Path(__file__).with_name('explorer-template.html').read_text()
    for key,val in {'@@DATA@@':json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c'),'@@META@@':json.dumps(meta,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c'),'@@FIRST@@':str(years[0]),'@@LAST@@':str(years[-1])}.items(): html=html.replace(key,val)
    output.write_text(html,encoding='utf-8')
    print(f'{len(years)} years; {len(data)} rows; {len(set(d for _,d,_,_ in data))-1} non-total destination labels')
if __name__=='__main__': main()
