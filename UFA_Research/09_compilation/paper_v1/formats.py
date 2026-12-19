"""Generate interchangeable TeX entry points. No venue or rights claim."""
from pathlib import Path
root=Path(__file__).resolve().parent
title='When Session Weights Reverse a UAV Fault Detection Comparison'
abstract=r"""Should unlabelled UAV telemetry enter training as normal data? I compare this policy with a control that matches total negative weight using only labelled examples. On ALFA, across 12 held-out sessions and every onset placement in a specified sensitivity analysis, inclusion raises mean average precision by 1.489 to 1.576 percentage points but lowers mean ROC AUC by 0.152 to 0.177 points. I compute the smallest redistribution of session weight that can erase each sign. Moving five percentage points between two sessions makes both metrics favour inclusion in one direction and both favour the control in the other, with all observations retained. Weighting by session length preserves the original disagreement. In a separate UAV-SEAD study of 64 labelled recordings, inclusion lowers average precision in all three folds, by 5.147 points on average. These results quantify sensitivity to evaluation choices for fixed models. They do not estimate operational detection performance."""
name='Muhammad Izhan'
aff='Independent researcher, Bengaluru, India'
short='Session weights in UAV fault detection'
for key,cls in dict(Preprint='[11pt,a4paper]{article}',Anonymous='[11pt,a4paper]{article}',IEEE='[conference]{IEEEtran}',Elsevier='[preprint,12pt]{elsarticle}',Springer='[runningheads]{llncs}',ACM='[manuscript,nonacm]{acmart}').items():
    head='\\documentclass'+cls+'\n'+r'\usepackage{amsmath,booktabs,graphicx,url}'+'\n'
    if key in ('Preprint','Anonymous'):
        head+=r'\usepackage[margin=25mm]{geometry}\usepackage[colorlinks=true,allcolors=teal]{hyperref}\usepackage{xcolor}'+'\n'
    if key=='ACM':
        head+=r'\settopmatter{printacmref=false,printfolios=true}\setcopyright{none}'+'\n'
    if key in ('Springer','Elsevier','IEEE'):
        head+=r'\usepackage[hidelinks]{hyperref}'+'\n'
    repo=r'The \href{https://github.com/izhan0102/ai-unmanned-fighter-research}{GitHub research archive} contains the original experiments at commit \texttt{63dc467}. See the paper folder in the current archive for the weight analysis.'
    if key=='Anonymous':
        repo='The identifying archive link is withheld for anonymous review.'
    head+=r'\newcommand{\availability}{'+repo+'}\n'+r'\begin{document}'+'\n'+r'\emergencystretch=2em'+'\n'
    author=r'\author{'+name+r'\\ '+aff+r'}\date{}'
    display=title.replace('a UAV',r'\\a UAV') if key in ('Preprint','Anonymous') else title
    if key=='Anonymous': author=r'\author{Anonymous manuscript}\date{}'
    if key=='IEEE':
        head=head.replace(r'\usepackage{amsmath',r'\usepackage[T1]{fontenc}\usepackage{amsmath')
    if key=='IEEE': author=r'\author{\IEEEauthorblockN{'+name+r'}\IEEEauthorblockA{'+aff+'}}'
    if key=='Springer': author=r'\titlerunning{'+short+r'}\author{'+name+r'}\authorrunning{M. Izhan}\institute{'+aff+'}'
    if key=='Elsevier':
        head+=r'\makeatletter\let\ps@pprintTitle\ps@plain\makeatother\begin{frontmatter}'+'\n'
        author=r'\author{'+name+r'}\address{'+aff+'}'
    if key=='ACM': author=r'\author{'+name+r'}\affiliation{\institution{Independent researcher}\city{Bengaluru}\country{India}}'
    head+=r'\title{' + display + '}\n'+author+'\n'
    if key not in ('Elsevier','ACM'): head+=r'\maketitle'+'\n'
    head+=r'\begin{abstract}'+'\n'+abstract+'\n'+r'\end{abstract}'+'\n'
    if key=='ACM':head+=r'\maketitle'+'\n'
    if key=='Elsevier':head+=r'\end{frontmatter}'+'\n'
    if key=='IEEE':head+=r'\begin{IEEEkeywords}UAV, anomaly detection, average precision, sensitivity analysis\end{IEEEkeywords}'+'\n'
    tail=r"""\input{body}
\input{refs}
\end{document}
"""
    if key=='Elsevier': tail=tail.replace(r'\input{refs}',r'\clearpage\input{refs}')
    (root/(key+'.tex')).write_text(head+tail,encoding='utf8')
