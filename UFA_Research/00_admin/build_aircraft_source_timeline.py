from pathlib import Path
import json,csv,io
root=Path('UFA_Research')
for ident in ['P28','P29']:
 d=json.loads((root/f'01_sources/web_archive/{ident}.json').read_text())
 fields=['id','title','abstract','stiType','distribution','copyright','created','modified','submittedDate','distributionDate','meetings','downloads','downloadsAvailable','related','subjectCategories']
 selected={k:d[k] for k in fields if k in d}
 selected['_extraction_note']='Only fields actually present in archived record; omitted abstract is not fabricated; repository dates are not publication dates.'
 (root/f'02_extractions/{ident}_metadata.json').write_text(json.dumps(selected,indent=2),encoding='utf-8')
rows=[
['S16','X-56A Completes Flight Series','NASA historical primary image article','https://www.nasa.gov/image-article/x-56a-completes-flight-series/','2026-12-01','Article body reviewed; page date 2019-12-11 differs from photo caption date 2019-06-11; reported success not raw performance data; Part 26'],
['S17','X-56B Begins New Flight Series','NASA historical primary programme article','https://www.nasa.gov/aeronautics/x-56b-begins-new-flight-series/','2026-12-01','Body reviewed; article 2021-05-06 describes April 19 flight and reused centerbody; no full configuration equivalence inferred; Part 26'],
['P28','System Identification of Flexible Aircraft: Lessons Learned from the X-56A Phase 1 Flight Tests','NASA NTRS primary metadata and abstract only','https://ntrs.nasa.gov/citations/20200002775','2026-12-01','Archived API JSON; abstract and meeting/download metadata reviewed; paper not downloaded/read; PDF link does not establish raw dataset availability; Part 26'],
['P29','System Identification of the X-56A from Flight Test Data --- Status Update','NASA NTRS primary presentation metadata only','https://ntrs.nasa.gov/citations/20220019228','2026-12-01','Archived API JSON has no abstract; title meeting/type/download metadata reviewed; presentation not read; 2022 identifier is not meeting/public release date; Part 26']]
p=root/'04_data/source_register.csv';data=p.read_bytes();assert not any((r[0]+',').encode() in data for r in rows)
b=io.StringIO(newline='');csv.writer(b,lineterminator='\n').writerows(rows);p.write_bytes(data+b.getvalue().encode())
timeline=[
['S14','2012-03-06','article date','2012-03-06','planned research description','X-56A','Planned vehicle description; no measured present-day configuration','Prospective statements remain plans'],
['S15','2014-01-23','article date','2014-01-23','programme description','X-56A','Historical modular research configuration differs from earlier propulsion description','Do not merge configurations or convert goals into achieved efficiency'],
['S16','2019-12-11','article date','2019-06-11','photo caption date','X-56A','NASA reports flutter suppression; image date is distinct from publication date','Does not provide reproducible raw signals or establish current status'],
['S17','2021-05-06','article date','2021-04-19','flight date in article context','X-56B','NASA says same centerbody as earlier A and new flight series','Shared centerbody does not establish identical entire vehicle/model'],
['P28','2020-04-20','repository created date','2020-01-06/2020-01-10','meeting interval','X-56A Phase 1','Record describes conference paper and phase-1 campaign in abstract','Creation date is not publication date; full methods not read'],
['P29','2022-12-23','repository created date','2023-01-21/2023-01-22','meeting interval','X-56A status presentation','Metadata identifies 2023 meeting and later public distribution','Identifier year and upload year do not establish publication date']]
with (root/'04_data/aircraft_source_timeline_v0_1.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f);w.writerow(['source','document_date','document_date_kind','event_date','event_date_kind','configuration_label','supported_observation','limit']);w.writerows(timeline)
inventory=[]
for ident in ['P28','P29']:
 d=json.loads((root/f'01_sources/web_archive/{ident}.json').read_text())
 for item in d.get('downloads',[]):
  inventory.append({'source':ident,'record_type':d['stiType'],'record_distribution':d['distribution'],'filename':item['name'],
   'mime_type':item['mimetype'],'download_type':item['type'],'url':'https://ntrs.nasa.gov'+item['links']['original'],
   'review_level':'Record metadata only; document not read','raw_timeseries_dataset_verified':False,
   'limit':'False means not verified in this inspection, not proof that no public dataset exists'})
(root/'04_data/aircraft_document_availability_v0_1.json').write_text(json.dumps(inventory,indent=2),encoding='utf-8')
print('Recorded six dated source entries and two document-versus-data availability records.')
