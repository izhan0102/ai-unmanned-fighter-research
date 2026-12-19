from pathlib import Path
d=Path(__file__).resolve().parent
title='Assessing AI Control in Unmanned Fighter Jet Trials: What Can Flight Records Establish?'
abstract='Reports of autonomous flight often leave unclear how long a particular AI function held control while an aircraft was unoccupied. I examine the YFQ-42A and a separate register of 23 flight-test accounts. Seven give individual test durations, but none supplies a precise matched duration of control for that flight. I derive the exact worst remaining uncertainty after requesting one aggregate count from a time-aligned binary record. Four shortest-path searches after feasibility processing suffice to score a menu in linear additional time. A batch extension requires symmetric bounds. A review found that the original experimental disclosure rule revealed almost every underlying window count. I corrected the rule and tested the method on UAV message timing. On a central target, minimax selection improved the guarantee over the best geometrically tied option in 3 of 37 ALFA files and 27 of 107 UAV-SEAD recordings. Actual outcomes could favour the simpler rule. These data test the mathematics of disclosure. Measuring AI control in a fighter still requires matched authority and occupancy records.'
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
    avail='Identifying details are withheld for review.' if k=='Anonymous' else bio+r'\par\noindent\textbf{GitHub research archive}\par\noindent{\footnotesize\url{https://github.com/izhan0102/ai-unmanned-fighter-research/tree/main/UFA_Research/09_compilation/aircraft_final}\par}'
    if k=='IEEE':
        link=avail.split(r'\url{')[1].split('}')[0]
        lines=r'\texttt{https://github.com/izhan0102/}\\\texttt{ai-unmanned-fighter-research/tree/main/}\\\texttt{UFA\_Research/09\_compilation/aircraft\_final}'
        avail=avail.split(r'\url{')[0]+r'\raggedright\href{'+link+'}{'+lines+r'}\par}'
    out+=[r'\newcommand{\availability}{'+avail+'}',r'\begin{document}',r'\emergencystretch=2em']
    if k=='Elsevier':out.append(r'\makeatletter\let\ps@pprintTitle\ps@plain\makeatother\begin{frontmatter}')
    display=title.replace(': What',r':\\What') if k in ('Preprint','Anonymous') else title
    out.append(r'\title{'+display+'}')
    out.append(dict(Anonymous=r'\author{Anonymous manuscript}\date{}',
        Preprint=r'\author{'+by+r'\\'+aff+r'}\date{}',
        IEEE=r'\author{\IEEEauthorblockN{'+by+r'}\IEEEauthorblockA{'+aff+'}}',
        Elsevier=r'\author{'+by+r'}\address{'+aff+'}',
        Springer=r'\titlerunning{Assessing AI Control in Unmanned Fighter Jet Trials}\author{'+by+r'}\authorrunning{M. Izhan}\institute{'+aff+'}',
        ACM=r'\author{'+by+r'}\affiliation{\institution{Independent researcher}\city{Bengaluru}\country{India}}')[k])
    if k not in ['ACM','Elsevier']:out.append(r'\maketitle')
    out+=[r'\begin{abstract}',abstract,r'\end{abstract}']
    if k=='Elsevier':out.append(r'\end{frontmatter}')
    if k=='ACM':out.append(r'\maketitle')
    if k=='IEEE':out.append(r'\begin{IEEEkeywords}Interval queries, optimal recovery, shortest paths, uncrewed aircraft, flight data\end{IEEEkeywords}')
    out+=[r'\input{body}',r'\input{refs}',r'\end{document}']
    (d/(k+'.tex')).write_text('\n'.join(out)+'\n',encoding='utf8')
