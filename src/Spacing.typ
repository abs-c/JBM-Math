#set page(width:570pt,height:auto,margin:24pt,fill:rgb("#fcfbf6"))
#set text(font:"JBM Math",size:26pt,fill:rgb("#122634"),fallback:false)
#show math.equation: set text(font:"JBM Math",fallback:false)
#let old = sys.inputs.at("version",default:"0.260")=="0.210"
#let tag(s) = block(above:15pt,below:9pt,width:100%)[#text(size:10pt,fill:rgb("#006e64"),s)]
#text(size:15pt)[JBM MATH #h(1fr) #if old [0.210] else [0.260]]
#tag("01   CALLIGRAPHIC    /    SCRIPT")
$ cal(A B C E F H L M R T) quad cal(f h i j k l t x y z) $
$ scr(A B C E F H L M R T) quad scr(f h i j k l t x y z) $
$ bold(cal(A B C E F H L M R T)) quad bold(cal(f h i j k l t x y z)) $
$ bold(scr(A B C E F H L M R T)) quad bold(scr(f h i j k l t x y z)) $
#tag("02   FRAKTUR    /    OPEN COUNTERS")
$ frak(C E G O Q) quad frak(I J L T) quad frak(f h i j k l t) $
$ bold(frak(C E G O Q)) quad bold(frak(I J L T)) quad bold(frak(f h i j k l t)) $
#tag("03   SIDE BEARINGS    /    REPEATED PAIRS")
$ bb(W W Y X m m w w) quad bb(F j L j T i) quad bb(R N C Q Z) $
$ cal(F i T j f l i j) quad scr(F i T j f l i j) quad frak(F i T j f l i j) $
#tag("04   ALTERNATING STYLES    /    ONE CELL EACH")
$ cal(H) scr(H) frak(H) bb(H) quad cal(L) scr(L) frak(L) bb(L) quad cal(F) scr(F) frak(F) bb(F) $
