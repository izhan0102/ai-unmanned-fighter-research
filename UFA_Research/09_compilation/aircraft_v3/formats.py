from pathlib import Path
d=Path(__file__).resolve().parent
title='Which Flight Log Window Should We Request? Exact Minimax Bounds for Uncrewed Aircraft Records'
abstract="""A flight archive may offer counts over selected time windows while withholding the underlying record. Which additional count best constrains a target interval? For binary histories with integer bounds on contiguous sums, I derive the exact worst remaining width for one request with bounded additive error. Four shortest-path searches after feasibility processing suffice to score each candidate in constant additional time. The same choice is optimal at every common error radius. For constraints centred at half the window length, a layered shortest-path algorithm selects an optimal fixed batch. I give counterexamples to extending this batch rule without centring and to relying on greedy selection. The single-request formula matched 24,640 exhaustive scores and 1,120 mixed-integer checks. On artificially masked timing records, the exact choice strictly improved on maximum overlap in 6 of 37 ALFA files and 40 of 107 UAV-SEAD recordings. It tied elsewhere. A secondary tie rule helped on ALFA but changed no choices on the second archive. These experiments measure recoverability of recorded counts, not aircraft performance."""
by='Muhammad Izhan'
aff='Independent researcher, Bengaluru, India'
bio='I am a B.E. student in Computer Science and Engineering at RNS Institute of Technology, Bengaluru, India. I conducted this work independently, without institutional support.'
for k,cls in dict(Preprint='[11pt,a4paper]{article}',Anonymous='[11pt,a4paper]{article}',IEEE='[conference]{IEEEtran}',Springer='[runningheads]{llncs}',ACM='[manuscript,nonacm]{acmart}',Elsevier='[preprint,12pt]{elsarticle}').items():
    out=[r'\documentclass'+cls]
    if k=='IEEE':out.append(r'\usepackage[T1]{fontenc}')
    out.append(r'\usepackage{amsmath,graphicx,booktabs,url}')
    if k in ('Preprint','Anonymous'):
        out.append(r'\usepackage[margin=25mm]{geometry}\usepackage{xcolor}\definecolor{ink}{HTML}{143B55}\usepackage[colorlinks,allcolors=ink]{hyperref}')
    elif k=='ACM':out.append(r'\settopmatter{printacmref=false,printfolios=true}\setcopyright{none}')
    else:out.append(r'\usepackage[hidelinks]{hyperref}')
    avail='Identifying details are withheld for review.' if k=='Anonymous' else bio+r' The \href{https://github.com/izhan0102/ai-unmanned-fighter-research/tree/main/UFA_Research/09_compilation/aircraft_v3}{research archive} accompanies this paper.'
    out+=[r'\newcommand{\availability}{'+avail+'}',r'\begin{document}',r'\emergencystretch=2em']
    if k=='Elsevier':out.append(r'\makeatletter\let\ps@pprintTitle\ps@plain\makeatother\begin{frontmatter}')
    display=title.replace('? Exact',r'?\\Exact') if k in ('Preprint','Anonymous') else title
    out.append(r'\title{'+display+'}')
    out.append(dict(Anonymous=r'\author{Anonymous manuscript}\date{}',
        Preprint=r'\author{'+by+r'\\'+aff+r'}\date{}',
        IEEE=r'\author{\IEEEauthorblockN{'+by+r'}\IEEEauthorblockA{'+aff+'}}',
        Elsevier=r'\author{'+by+r'}\address{'+aff+'}',
        Springer=r'\titlerunning{Minimax Bounds for Flight Log Windows}\author{'+by+r'}\authorrunning{M. Izhan}\institute{'+aff+'}',
        ACM=r'\author{'+by+r'}\affiliation{\institution{Independent researcher}\city{Bengaluru}\country{India}}')[k])
    if k not in ['ACM','Elsevier']:out.append(r'\maketitle')
    out+=[r'\begin{abstract}',abstract,r'\end{abstract}']
    if k=='Elsevier':out.append(r'\end{frontmatter}')
    if k=='ACM':out.append(r'\maketitle')
    if k=='IEEE':out.append(r'\begin{IEEEkeywords}Interval queries, optimal recovery, shortest paths, uncrewed aircraft, flight data\end{IEEEkeywords}')
    out+=[r'\input{body}',r'\input{refs}',r'\end{document}']
    (d/(k+'.tex')).write_text('\n'.join(out)+'\n',encoding='utf8')
