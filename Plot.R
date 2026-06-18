library(DiagrammeR)

g<- grViz("
digraph workflow {

graph [
layout = dot,
rankdir = TB,
nodesep = 0.5,
ranksep = 0.7
]

node [
shape = box,
style = 'rounded,filled',
fontname = Helvetica,
fontsize = 18,
color = '#4D4D4D',
penwidth = 1.5
]

edge [
color = '#7A7A7A',
penwidth = 1.5,
arrowsize = 0.8
]

weather [
label='Environmental Data

Temperature
Snow
Blizzard
PM2.5',
fillcolor='#DCEEF9'
]

aou [
label='All of Us
Longitudinal Cohort

2018–2024',
fillcolor='#DCEEF9'
]

linkage [
label='ZIP3-Date Linkage',
fillcolor='#F3F3F3'
]

attention [
label='Attention Outcome',
fillcolor='#FFF4CC'
]

cognition [
label='Subjective Cognitive Difficulty',
fillcolor='#FFF4CC'
]

pooled [
label='Pooled Models',
fillcolor='#E3F2DF'
]

fe [
label='Fixed Effects
and Demeaned Models',
fillcolor='#E3F2DF'
]

lag [
label='Lagged Models',
fillcolor='#E3F2DF'
]

event [
label='Event Study',
fillcolor='#E3F2DF'
]

psych [
label='Psychosocial Correlates

Mental Health
Loneliness
Social Function',
fillcolor='#FDE7D9'
]

brfss [
label='External Replication

BRFSS 2024',
fillcolor='#FDE7D9'
]

ml [
label='Exploratory ML

DML
Causal Forest
cVAE',
fillcolor='#EADCF8'
]

conclusion [
label='Key Finding

Psychosocial Factors >
Environmental Exposures',
fillcolor='#555555',
fontcolor='white',
fontsize=20,
penwidth=2
]

weather -> linkage
aou -> linkage

linkage -> attention
linkage -> cognition

attention -> pooled
cognition -> pooled

pooled -> fe
fe -> lag
lag -> event

event -> psych

psych -> brfss
psych -> ml

brfss -> conclusion
ml -> conclusion

}
")



library(DiagrammeR)
library(DiagrammeRsvg)
library(rsvg)

 

svg <- export_svg(g)

writeLines(svg, "workflow.svg")

rsvg_pdf("workflow.svg",
         "workflow.pdf")

rsvg_png("workflow.svg",
         "workflow.png",
         width = 3000)
