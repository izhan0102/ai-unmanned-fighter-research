from pathlib import Path
import urllib.request,json,datetime,csv,io
root=Path('UFA_Research')
for repo in ['microsoft/semantic_parsing_with_constrained_lm','uiuc-focal-lab/syncode']:
 def get(path):
  req=urllib.request.Request('https://api.github.com/repos/'+repo+path,headers={'User-Agent':'Academic research review'})
  with urllib.request.urlopen(req,timeout=40) as r:return json.load(r)
 meta=get('');commit=get('/commits/'+meta['default_branch']);readme=get('/readme')
 row={'repository':meta['full_name'],'url':meta['html_url'],'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'commit':commit['sha'],'license':meta.get('license'),'readme_path':readme['path'],'readme_sha':readme['sha'],'status':'Author-linked artifact metadata verified; implementation not executed or reproduced'}
 (root/'01_sources/artifact_metadata'/('part_21_'+repo.replace('/','__')+'.json')).write_text(json.dumps(row,indent=2),encoding='utf-8')
 print(repo,commit['sha'])
records=[
['P24','Proof-Carrying Code','archived scanned primary conference paper','https://homes.cs.washington.edu/~mernst/teaching/6.893/readings/necula-popl97.pdf','2026-12-01','PDF pages 1-4 visually read; extraction blank; remaining proofs/case studies not reviewed; Part 21'],
['P25','Constrained Language Models Yield Few-Shot Semantic Parsers','archived primary conference paper','https://aclanthology.org/2021.emnlp-main.608/','2026-12-01','PDF pages 2-4 read; 3-4 visually checked; methods-focused not complete results review; author artifact metadata verified not executed; Part 21'],
['P26','Improving LLM Code Generation with Grammar Augmentation (SynCode; arXiv v1 PDF title)','archived version-specific primary preprint','https://arxiv.org/abs/2403.01632v1','2026-12-01','PDF pages 1-4 read; 2-3 visually checked; proofs/benchmarks not fully reviewed; current index title differs; artifact metadata verified not executed; Part 21'],
['P27','Runtime Assurance of Aeronautical Products: Preliminary Recommendations','archived NASA technical memorandum NASA/TM-20220015734 (January 2023)','https://ntrs.nasa.gov/citations/20220015734','2026-12-01','PDF pages 7-8 and 11-12 read; 7-8 visually checked; preliminary guidance not certification or current legal standard; Part 21']]
p=root/'04_data/source_register.csv';data=p.read_bytes();assert not any((r[0]+',').encode() in data for r in records)
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerows(records);p.write_bytes(data+buf.getvalue().encode())
bibs={
'P24':'''@inproceedings{necula1997proofcarrying,
 title={Proof-Carrying Code}, author={George C. Necula},
 booktitle={Proceedings of POPL 1997}, year={1997},
 url={https://homes.cs.washington.edu/~mernst/teaching/6.893/readings/necula-popl97.pdf},
 note={Manual transcription from scanned paper; reviewed PDF pages 1--4}
}
''',
'P26':'''@misc{ugare2024syncodev1,
 title={Improving LLM Code Generation with Grammar Augmentation},
 author={Shubham Ugare and Tarun Suresh and Hangoo Kang and Sasa Misailovic and Gagandeep Singh},
 year={2024}, eprint={2403.01632}, archivePrefix={arXiv},
 url={https://arxiv.org/abs/2403.01632v1},
 note={Archived v1 PDF title; current index title differs; manual transcription}
}
''',
'P27':'''@techreport{bratpai2023rta,
 title={Runtime Assurance of Aeronautical Products: Preliminary Recommendations},
 author={Guillaume Brat and Ganesh Pai}, institution={NASA},
 number={NASA/TM-20220015734}, year={2023}, month={January},
 url={https://ntrs.nasa.gov/citations/20220015734},
 note={Manual transcription from report title page; preliminary recommendations}
}
'''}
for ident,text in bibs.items():(root/f'01_sources/bibliography/{ident}.bib').write_bytes(text.encode())
