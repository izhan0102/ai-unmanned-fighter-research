from pathlib import Path
d=Path(__file__).resolve().parent
title='Evidence and Uncertainty in AI-Controlled Uncrewed Aircraft: An Empirical Analysis of Public Flight Reports'
abstract="""How much time did an aircraft actually fly without an onboard pilot and under artificial intelligence (AI) control? I coded 23 public flight reports for six types of evidence. Eighteen described uncrewed aircraft and eighteen described automated flight functions, but only thirteen established both. Three linked AI flight control to an uncrewed platform. Seven gave a numerical test duration. Two other reports supplied partial evidence of time under AI control, one an approximate duration for a flight and the other a lower bound across a series. None paired a numerical whole-flight duration with a precise duration under automated control for the same flight. I show how to bound joint exposure when only totals or incomplete intervals are available. On public UAV data, weighting files instead of individual message gaps changed a reported percentage by 7.17 points. The common problem is a mismatch between the quantity measured and the claim drawn from it. These results describe the selected evidence, with no inference about fleet readiness."""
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
    avail='Identifying details are withheld for review.' if k=='Anonymous' else bio+r' The \href{https://github.com/izhan0102/ai-unmanned-fighter-research/tree/main/UFA_Research/09_compilation/aircraft_v2}{research archive} accompanies this paper.'
    out+=[r'\newcommand{\availability}{'+avail+'}',r'\begin{document}',r'\emergencystretch=2em']
    if k=='Elsevier':out.append(r'\makeatletter\let\ps@pprintTitle\ps@plain\makeatother\begin{frontmatter}')
    display=title.replace(': An',r':\\An') if k in ('Preprint','Anonymous') else title
    out.append(r'\title{'+display+'}')
    out.append(dict(Anonymous=r'\author{Anonymous manuscript}\date{}',
        Preprint=r'\author{'+by+r'\\'+aff+r'}\date{}',
        IEEE=r'\author{\IEEEauthorblockN{'+by+r'}\IEEEauthorblockA{'+aff+'}}',
        Elsevier=r'\author{'+by+r'}\address{'+aff+'}',
        Springer=r'\titlerunning{Evidence and Uncertainty in Uncrewed Aircraft}\author{'+by+r'}\authorrunning{M. Izhan}\institute{'+aff+'}',
        ACM=r'\author{'+by+r'}\affiliation{\institution{Independent researcher}\city{Bengaluru}\country{India}}')[k])
    if k not in ['ACM','Elsevier']:out.append(r'\maketitle')
    out+=[r'\begin{abstract}',abstract,r'\end{abstract}']
    if k=='Elsevier':out.append(r'\end{frontmatter}')
    if k=='ACM':out.append(r'\maketitle')
    if k=='IEEE':out.append(r'\begin{IEEEkeywords}Uncrewed aircraft, flight testing, artificial intelligence, autonomy, human supervision\end{IEEEkeywords}')
    out+=[r'\input{body}',r'\input{refs}',r'\end{document}']
    (d/(k+'.tex')).write_text('\n'.join(out)+'\n',encoding='utf8')
