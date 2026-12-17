#!/usr/bin/env python3
"""Recreate the 2019–2025 MOF transcription from the historical YTD column
and the archived 2024–2025 CSV. Run next to the provided CSV files."""
from pathlib import Path
import csv
from decimal import Decimal
D=Path(__file__).resolve().parent
with (D/'source-2024-2025.csv').open(encoding='utf-8-sig',newline='') as f:
    existing=list(csv.DictReader(f))
base=[row for row in existing if row['year']=='2024']
BY_YEAR = {
2019:'100327050,32517871,26738396,1506509,8107831,12021218,6968727,638372,2489773,4683681,1075512,1190656,480903,42299,4273,62814,57827,22224,198052,156,52209,101547,629,98502,128777,177129,27431,366,7977,1845,78981,120,164621,,30677,12884,27725,69099,586,116,11,538724',
2020:'122464515,41990110,33045104,1615702,9347073,14470441,8650838,943342,2622945,4821445,912971,1365314,452158,31237,5879,95687,117897,19526,154091,413,36080,103888,777,126054,166900,236558,25337,866,5737,3107,127459,511,265682,7,27027,14995,29368,50695,1003,33,12,580246',
2021:'155504389,49028486,44680795,2036785,11895790,18762848,11604522,1864480,2988410,6276759,1134591,1659454,494834,54454,14482,162806,466387,28114,206455,205,50068,127304,1661,110003,337064,303804,21649,658,6556,5086,172682,2285,200553,,60790,26161,38517,67292,2084,61,163,609291',
2022:'184144048,57556656,49202069,3233786,15779985,20513478,13996524,2465220,3736318,9295429,1542638,1967748,527751,78624,11348,273511,823750,129991,323250,177,72824,146303,2116,181508,262957,482264,10614,1415,5697,3746,169537,5762,289328,6,78240,28789,68765,77524,2249,5,258,795888',
2023:'166619253,47274863,43106051,3497701,15655637,21095455,11375842,2759098,2612226,8714527,1629435,2381035,475882,64295,7645,345290,1956420,78959,642483,206,68251,156413,1143,243692,201193,687545,3486,551,2393,3690,101946,1486,327743,,145648,39644,100193,68143,1457,1,783,790802',
}
def source(y):
    m=f'{y-1911}12'
    name='%E9%9B%BB%E5%AD%90%E6%9B%B8.pdf#page=84' if y<2021 else f'9080_{m}.pdf#page=15'
    return f'https://service.mof.gov.tw/public/Data/statistic/trade/monthly/{m}/{name}'
all_rows=[]
for y, vec in BY_YEAR.items():
    parts=vec.split(',')
    assert len(parts)==len(base)==42
    world=Decimal(parts[0])
    for sample,val in zip(base,parts):
        row=dict(sample)
        row.update(year=str(y),exports_usd_thousands=val,share_of_world_total_pct=f'{100*Decimal(val)/world:.8f}' if val else '',source_pdf=source(y))
        all_rows.append(row)
all_rows+=existing
for y in range(2019,2026):
    rows=[r for r in all_rows if int(r['year'])==y]
    assert len(rows)==len({r['destination'] for r in rows})==42
    total=next(int(r['exports_usd_thousands']) for r in rows if r['row_type']=='world_total')
    assert total==sum(int(r['exports_usd_thousands']) for r in rows if r['row_type']!='world_total' and r['exports_usd_thousands'])
    assert all(r['source_pdf']==source(y) for r in rows)
    us=next(int(r['exports_usd_thousands']) for r in rows if r['destination']=='U.S.A.')
    print(y,total,us,f'{100*us/total:.3f}%')
with (D/'source-transcription.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=base[0].keys());w.writeheader();w.writerows(all_rows)
