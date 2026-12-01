from pathlib import Path
import json,csv,io,urllib.request
root=Path('UFA_Research')
repo='alireza-javanmardi/conformal-RUL-intervals'
try:
 def get(url):
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Academic artifact availability review'}),timeout=40) as response:return json.load(response)
 meta=get('https://api.github.com/repos/'+repo);commit=get('https://api.github.com/repos/'+repo+'/commits/'+meta['default_branch'])
 record={'source':'P31 paper footnote','repository':meta['full_name'],'url':meta['html_url'],'commit':commit['sha'],
  'license':meta.get('license'),'status':'Metadata verified; code not executed or experimentally reproduced'}
except Exception as error:record={'repository':repo,'status':'Not verified','error':str(error)}
(root/'01_sources/artifact_metadata/P31_conformal_RUL.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
records=[
['P30','Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation','primary paper from NASA-linked dataset archive','https://doi.org/10.1109/PHM.2008.4711414','2026-12-01','Part 28: embedded source PDF archived; abstract/introduction and pages 6-8 reviewed; page 7 visually checked; simulator not reproduced'],
['P31','Conformal Prediction Intervals for Remaining Useful Lifetime Estimation (arXiv v1)','version-pinned primary preprint','https://arxiv.org/abs/2212.14612v1','2026-12-01','Part 28: pages 1 and 3-8 targeted reading; visual pages 4 and 7; version-date/cap-formula caveats; artifact metadata verification only'],
['P32','Operating-Condition Normalization in C-MAPSS: Matched Historical Baselines Multi-Seed Robustness and Prognostic-Score Trade-offs','version-pinned primary preprint','https://arxiv.org/abs/2611.28759v1','2026-12-01','Part 28: pages 1-3 and selected page-11 release text; visual page 2; not independent reproduction; no novelty inferred'],
['P33','A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification (v6)','version-pinned primary tutorial','https://arxiv.org/abs/2107.07511v6','2026-12-01','Part 28: title and selected pages 4-6; visual page 5 plus contents page 2; theorem assumptions/recipe only; not complete tutorial review']]
p=root/'04_data/source_register.csv';data=p.read_bytes();assert not any(line.startswith((r[0]+',').encode()) for line in data.splitlines() for r in records)
b=io.StringIO(newline='');csv.writer(b,lineterminator='\n').writerows(records);p.write_bytes(data+b.getvalue().encode())
bibs={
'P30':'''@inproceedings{saxena2008damage,
 title={Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation},
 author={Abhinav Saxena and Kai Goebel and Don Simon and Neil Eklund},
 booktitle={2008 International Conference on Prognostics and Health Management}, year={2008},
 doi={10.1109/PHM.2008.4711414}, note={Archived from NASA-linked dataset; manual primary-source transcription}
}
''',
'P31':'''@misc{javanmardi2022conformalv1,
 title={Conformal Prediction Intervals for Remaining Useful Lifetime Estimation},
 author={Alireza Javanmardi and Eyke Hullermeier}, year={2022},
 eprint={2212.14612}, archivePrefix={arXiv}, url={https://arxiv.org/abs/2212.14612v1},
 note={v1 arXiv stamp December 2022; PDF title-page date January 2023; manual transcription}
}
''',
'P32':'''@misc{adeel2026normalizationv1,
 title={Operating-Condition Normalization in C-MAPSS: Matched Historical Baselines, Multi-Seed Robustness, and Prognostic-Score Trade-offs},
 author={Mohammad Adeel}, year={2026}, eprint={2611.28759}, archivePrefix={arXiv},
 url={https://arxiv.org/abs/2611.28759v1}, note={Version 1; primary preprint; not independently reproduced}
}
''',
'P33':'''@misc{angelopoulos2022gentlev6,
 title={A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification},
 author={Anastasios N. Angelopoulos and Stephen Bates}, year={2022},
 eprint={2107.07511}, archivePrefix={arXiv}, url={https://arxiv.org/abs/2107.07511v6},
 note={Version 6; December 2022 PDF; manual transcription}
}
'''}
for ident,value in bibs.items():(root/f'01_sources/bibliography/{ident}.bib').write_bytes(value.encode())
scope={'date':'2026-12-01','P30':{'text_pages':[1,6,7,8],'visual_pages':[7]},'P31':{'text_pages':[1,3,4,5,6,7,8],'visual_pages':[4,7]},
 'P32':{'text_pages':[1,2,3,11],'limit':'Selected release/limitation text on page 11; results not reproduced','visual_pages':[2]},
 'P33':{'text_pages':[1,4,5,6],'visual_pages':[2,5],'limit':'Page 2 is contents, not recipe; actual recipe reviewed on page 5'},
 'scope':'Targeted source reading, not complete reading of all archived pages'}
(root/'07_logs/part_28_reading_scope.json').write_text(json.dumps(scope,indent=2),encoding='utf-8')
print('Registered four targeted sources, bibliography and P31 artifact availability:',record['status'])
