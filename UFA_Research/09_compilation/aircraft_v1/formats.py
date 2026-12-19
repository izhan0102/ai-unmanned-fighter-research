from pathlib import Path
d=Path(__file__).resolve().parent
title='AI and Unmanned Fighter Aircraft: What Nine Flight Reports Establish'
abstract="""Can a public flight demonstration establish that an uncrewed aircraft flew under artificial intelligence (AI) control? I examine nine flight reports from five countries, separating crew location, demonstrated automation, explicit AI attribution, supervision and time under control. Seven reports describe an uncrewed platform and six describe an automated flight function. Four establish both, of which one explicitly attributes flight control to AI. Three reports give a numerical test duration. None quantifies how long the named automated function held authority. I propose reporting active, inactive and unresolved time separately and show how missing intervals bound the result. In a separate analysis of 2,166 public UAV status-message gaps, changing the unit of aggregation alters the fraction above 200 milliseconds by 7.17 percentage points. Neither estimate measures initial detection latency. The findings concern the evidence available to a reader, without estimating aircraft readiness or operational reliability."""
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
    avail='Identifying details are withheld for review.' if k=='Anonymous' else bio+r' The \href{https://github.com/izhan0102/ai-unmanned-fighter-research/tree/main/UFA_Research/09_compilation/aircraft_v1}{research archive} accompanies this paper.'
    out+=[r'\newcommand{\availability}{'+avail+'}',r'\begin{document}',r'\emergencystretch=2em']
    if k=='Elsevier':out.append(r'\makeatletter\let\ps@pprintTitle\ps@plain\makeatother\begin{frontmatter}')
    display=title.replace(': What',r':\\What') if k in ('Preprint','Anonymous') else title
    out.append(r'\title{'+display+'}')
    out.append(dict(Anonymous=r'\author{Anonymous manuscript}\date{}',
        Preprint=r'\author{'+by+r'\\'+aff+r'}\date{}',
        IEEE=r'\author{\IEEEauthorblockN{'+by+r'}\IEEEauthorblockA{'+aff+'}}',
        Elsevier=r'\author{'+by+r'}\address{'+aff+'}',
        Springer=r'\titlerunning{AI and Unmanned Fighter Aircraft}\author{'+by+r'}\authorrunning{M. Izhan}\institute{'+aff+'}',
        ACM=r'\author{'+by+r'}\affiliation{\institution{Independent researcher}\city{Bengaluru}\country{India}}')[k])
    if k not in ['ACM','Elsevier']:out.append(r'\maketitle')
    out+=[r'\begin{abstract}',abstract,r'\end{abstract}']
    if k=='Elsevier':out.append(r'\end{frontmatter}')
    if k=='ACM':out.append(r'\maketitle')
    if k=='IEEE':out.append(r'\begin{IEEEkeywords}Uncrewed aircraft, flight testing, artificial intelligence, autonomy, human supervision\end{IEEEkeywords}')
    out+=[r'\input{body}',r'\input{refs}',r'\end{document}']
    (d/(k+'.tex')).write_text('\n'.join(out)+'\n',encoding='utf8')
