library(DiagrammeR)

grViz("

digraph architecture {

graph[
layout=dot
rankdir=TB
splines=ortho
nodesep=0.5
ranksep=0.8
bgcolor=white
]

node[
shape=box
style='rounded,filled'
fontname='Helvetica'
fontsize=11
]
 

AOU[
label='All of Us Research Program\n633,537 Participants'
fillcolor='#D6EAF8'
fontsize=16
]

 

T[
label='Socioeconomic\n516,426'
fillcolor='#D6EAF8'
]

M[
label='Psychosocial\n633,537'
fillcolor='#D5F5E3'
]

Y[
label='Disease EHR\n256,530'
fillcolor='#FADBD8'
]

L[
label='Laboratory\n474,829'
fillcolor='#FCF3CF'
]

C[
label='Behavioral\n215,221'
fillcolor='#FDEBD0'
]

G[
label='Genomics\n103,867'
fillcolor='#E8DAEF'
]
 

VAET[
label='VAE_T'
fillcolor='white'
]

VAEM[
label='VAE_M'
fillcolor='white'
]

NETWORK[
label='Disease Network\nLouvain Communities'
fillcolor='#F8C471'
]

VAEY[
label='VAE_Y'
fillcolor='white'
]

VAEL[
label='VAE_L'
fillcolor='white'
]

VAEC[
label='VAE_C'
fillcolor='white'
]

VAEG[
label='VAE_G'
fillcolor='white'
]

 

ZT[
label='ZT\n4 dims'
fillcolor='#EBF5FB'
]

ZM[
label='ZM\n20 dims'
fillcolor='#EAFAF1'
]

ZY[
label='ZY\n10 dims'
fillcolor='#FDEDEC'
]

ZL[
label='ZL\n8 dims'
fillcolor='#FEF9E7'
]

ZC[
label='ZC\n3 dims'
fillcolor='#FEF5E7'
]

ZG[
label='ZG\n10 dims'
fillcolor='#F5EEF8'
]

 

MED[
shape=ellipse
label='Latent Mediation Engine'
fillcolor='#F4ECF7'
fontsize=14
]

PATH[
label='4 × 20 × 10\n=\n800 Pathways'
fillcolor='#F9EBEA'
fontsize=15
]

ADJ[
label='Adjusted for\nZL + ZC + ZG'
fillcolor='#EAECEE'
]
 

TOP[
label='Top-ranked Pathways\n\nZT2→ZM13→ZY9\nZT2→ZM19→ZY9\nZT2→ZM4→ZY9'
fillcolor='#FCF3CF'
fontsize=13
]

 

BIO[
label='Socioeconomic Disadvantage\n↓\nPsychosocial Vulnerability\n↓\nCardiometabolic Multimorbidity'
fillcolor='#FADBD8'
fontsize=14
]

 

AOU -> T
AOU -> M
AOU -> Y
AOU -> L
AOU -> C
AOU -> G

T -> VAET -> ZT
M -> VAEM -> ZM

Y -> NETWORK -> VAEY -> ZY

L -> VAEL -> ZL
C -> VAEC -> ZC
G -> VAEG -> ZG

ZT -> MED
ZM -> MED
ZY -> MED

ZL -> ADJ
ZC -> ADJ
ZG -> ADJ

ADJ -> MED

MED -> PATH

PATH -> TOP

TOP -> BIO

}
")