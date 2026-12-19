from pathlib import Path
import json
d=Path(__file__).resolve().parent
r=json.loads((d/'reports.json').read_text(encoding='utf-8-sig'))
refs=[r'\begin{thebibliography}{99}']
for x in r:
    name=x['title'].replace('’',"'")
    name=name.replace('&',r'\&').replace('®','')
    url=x['url'].replace('&',r'\&')
    refs.append(r'\bibitem{'+x['id']+'} '+x['issuer']+r'. \href{'+url+'}{'+name+'}. '+x['date']+'.')
refs.append(r'\bibitem{alfus} NIST. \href{https://doi.org/10.6028/NIST.SP.1011-II-1.0}{Autonomy Levels for Unmanned Systems (ALFUS) Framework, Vol. II: Framework Models}. SP 1011-II-1.0, 2007.')
refs.append(r"""\bibitem{easa} European Union Aviation Safety Agency. \href{https://www.easa.europa.eu/en/document-library/general-publications/easa-artificial-intelligence-concept-paper-issue-2}{Artificial Intelligence Concept Paper, Issue 2}. Guidance for Level 1 and 2 machine-learning applications. Publication summary, 2024.
\bibitem{icarous} A. Dutle et al. \href{https://arxiv.org/abs/2012.03745}{From Requirements to Autonomous Flight: An Overview of the Monitoring ICAROUS Project}. arXiv:2012.03745, 2020.
\bibitem{wang} X. Wang et al. \href{https://doi.org/10.3390/aerospace13121178}{TriGraph-MT: Feature-Prior-Guided Tri-Graph Learning and Transformer--Mamba Fusion Network for UAV Sensor Anomaly Detection}. Aerospace 13(12), 1178, 2026.
\bibitem{kim} S. Kim et al. \href{https://doi.org/10.1609/aaai.v36i7.20680}{Towards a Rigorous Evaluation of Time-Series Anomaly Detection}. AAAI 36(7), 7194--7201, 2022.
\bibitem{alfa} A. Keipour, M. Mousaei and S. Scherer. \href{https://arxiv.org/abs/1907.06268v2}{ALFA: A Dataset for UAV Fault and Anomaly Detection}. arXiv:1907.06268v2.
\bibitem{sezgin} A. Sezgin. \href{https://doi.org/10.5281/zenodo.22995000}{Federated Flight Anomaly Detection with Self-Supervised Forecasting: A Flight-Disjoint Evaluation}. Software, Zenodo, 2026.
\bibitem{ap} B. Carterette, J. Allan and R. Sitaraman. \href{https://ciir.cs.umass.edu/pubfiles/ir-475.pdf}{Minimal Test Collections for Retrieval Evaluation}. SIGIR, 268--275, 2006. \href{https://doi.org/10.1145/1148170.1148219}{doi:10.1145/1148170.1148219}.
\bibitem{auc} P. Li. \href{https://arxiv.org/abs/2612.01729v1}{Certifying Remaining AUC with Selective Verification}. Appendix D. arXiv:2612.01729v1, 2026.
\bibitem{sead} A. Kabaoglu and S. Sariel. \href{https://arxiv.org/abs/2602.13900v1}{UAV-SEAD: State Estimation Anomaly Dataset for UAVs}. arXiv:2602.13900v1, 2026.
\end{thebibliography}""")
(d/'refs.tex').write_text('\n'.join(refs)+'\n',encoding='utf8')
