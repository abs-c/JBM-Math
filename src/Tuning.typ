#import "gridline.typ": piecewise, xarrow
#let old = sys.inputs.at("version",default:"0.260") == "0.200"
#set page(width:560pt,height:auto,margin:32pt,fill:rgb("#fcfbf6"))
#set text(font:"JBM Math",size:23pt,fill:rgb("#122634"),fallback:false)
#show math.equation: set text(font:"JBM Math",fallback:false)
#let title(s) = block(width:100%,above:16pt,below:14pt)[
  #text(size:10pt,fill:rgb("#006e64"),s)
  #line(length:100%,stroke:0.5pt+rgb("#b6c8c5"))
]
#text(size:15pt)[JBM MATH #h(1fr) #if old [0.200] else [0.260]]
#title("01    SUMMATION WITH INTEGRAL    /    U+2A0B")
#v(12pt)
#align(center)[#text(size:38pt)[⨋] #h(1em) #text(size:31pt)[$display(⨋)_D f(x) dif x$] #h(1em) $sum integral quad ⨋$]
 #v(11pt)
#title("02    ARROW TERMINALS    /    LABELS")
#align(center)[↦ ⟼ ⟻ ⟽ ⟾ ⟿ ⤎ ⤏ ⤐ ⤑ ⤔ ⤕]
#if old [$ A stretch(->,size:#5em)^(f) B stretch(->,size:#5em)^(g) C $] else [$ A xarrow(f) B xarrow(g) C $]
#title("03    DELIMITERS    /    ACCENTS")
#let choose = if old { math.cases } else { piecewise }
$ f(x)=choose((x^2-1)/(x-1) quad & x!=1, 2 quad & x=1) quad overparen(A B C) quad underparen(D E F) $
#title("04    CALLIGRAPHIC    /    SCRIPT    /    FRAKTUR")
$ cal(A B C F L R x y z) quad bold(cal(A B C F L R x y z)) $
$ scr(A B C F L R x y z) quad bold(scr(A B C F L R x y z)) $
$ frak(A B C F L R x y z) quad bold(frak(A B C F L R x y z)) $
