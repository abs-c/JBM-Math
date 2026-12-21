#import "gridline.typ": piecewise, xarrow
#let ink = rgb("#122634")
#let sea = rgb("#006E64")
#let mute = rgb("#4E6771")
#let paper = rgb("#FCFBF6")
#let rule = rgb("#B6C8C5")
#let face = "JBM Math"
#set page(width: 560pt,height: 746pt,margin:0pt, fill:paper)
#set text(font:face, size:11pt,fill:ink,fallback:false)
#show math.equation: set text(font:face,fallback:false)
#let at(x,y,body)=place(top+left,dx:x*1pt,dy:y*1pt,body)
#let label(x,y,s,col:mute,sz:9)=at(x,y,text(size:sz*1pt,fill:col,s))
#let divider(y)=at(36,y,line(length:488pt,stroke:0.55pt+rule))
#let eq(y,sz,e,col:ink)=at(36,y,block(width:488pt)[#set text(size:sz*1pt,fill:col)
#align(center,e)])
#let pagehead(i,topic)={
  label(36,26,[JBM MATH   /   0.261],col:sea)
  label(524-5.4*topic.len(),26,topic)
  divider(46)
  divider(695)
  label(36,708,link(<p2>)[JBM MATH     /     CONTENTS])
  label(480,708,[#if i < 10 [0]#i / 15],col:sea)
}
#let band(y,s)={divider(y);label(36,y+13,s,col:sea)}
#set document(title: "JBM Math  /  Type specimen 0.261")
#show heading: it => box(width:0pt,height:0pt)
#let row(y,s,sz:17)=label(36,y,s,sz:sz,col:ink)
#heading(level:1)[JBM Math] <p1>
#pagehead(1,"JBM MATH")
#label(33,87,[JBM Math],sz:76,col:ink)
#label(38,185,[A MONOSPACED MATH FAMILY     /     REGULAR + BOLD],col:sea,sz:14)
#for i in range(8) {
 at(36+61*i,259,rect(width:61pt,height:129pt,fill:if calc.even(i){rgb("#DBEEE8")}else{rgb("#EFF3ED")}))
}
#label(36,277,[𝑥𝒻ℝ⟶∂ℭπ],sz:61/0.6,col:sea)
#eq(455,30,$ e^(i pi) + 1 = 0 $)
#band(568,[DESIGN GRID])
#for (i,(v,k)) in (("600","CELL WIDTH"),("330","MATH AXIS"),("1000","UNITS PER EM")).enumerate(){
 label(36+i*171,604,v,sz:32,col:ink)
 label(36+i*171,652,k,col:sea)
}
#pagebreak()
#heading(level:1)[Contents] <p2>
#pagehead(2,"CONTENTS")
#label(34,68,[Contents],sz:31,col:ink)
#band(140,[01    DESIGN])
#label(36,184,link(<p3>)[03  The grid],sz:13,col:ink)
#label(281,184,link(<p4>)[04  Latin and Greek],sz:13,col:ink)
#label(36,222,link(<p5>)[05  Special alphabets],sz:13,col:ink)
#label(281,222,link(<p6>)[06  Bold],sz:13,col:ink)
#band(276,[02    NOTATION])
#label(36,320,link(<p7>)[07  Operators],sz:13,col:ink)
#label(281,320,link(<p8>)[08  Symbol families],sz:13,col:ink)
#label(36,358,link(<p9>)[09  Arrows and fences],sz:13,col:ink)
#band(412,[03    FORMULAS])
#label(36,456,link(<p10>)[10  Math layout],sz:13,col:ink)
#label(281,456,link(<p11>)[11  Nested structures],sz:13,col:ink)
#label(36,494,link(<p12>)[12  Analysis and probability],sz:13,col:ink)
#label(281,494,link(<p13>)[13  Statistical physics],sz:13,col:ink)
#band(548,[04    REFERENCE])
#label(36,592,link(<p14>)[14  Optical sizes],sz:13,col:ink)
#label(281,592,link(<p15>)[15  Using JBM Math],sz:13,col:ink)
#pagebreak()
#heading(level:1)[The grid] <p3>
#pagehead(3,"THE GRID")
#label(34,68,[The grid],sz:31,col:ink)
#band(123,[01    SIXTEEN CELLS   /   ONE OR TWO CELLS PER SYMBOL])
#for i in range(16) {
  at(36+30.5*i,169,rect(width:30.5pt,height:58pt,fill:if calc.even(i){rgb("#E2F1EC")}else{rgb("#F0F3EC")}))
}
#label(36,177,[xπ0ℝ𝒜∂⟶⟺⟼∞Σ∫Ω],sz:30.5/0.6,col:sea)
#band(269,[02    INLINE MATH   /   10, 12 AND 15 PT])
#for (i,size) in (10,12,15).enumerate(){
 at(36,316+i*34,text(size:size*1pt)[Let $x in bb(R)^n$ and $f(x) = sum_(i=1)^n x_i^2$. Then $f(x) >= 0$.])
}
#band(438,[03    SPACE CHARACTERS   /   ADVANCE IN FONT UNITS])
#for (i,(cp,title,width)) in ((0x2003,"EM",1200),(0x2002,"EN",600),(0x2004,"THREE-PER-EM",400),(0x2005,"FOUR-PER-EM",300),(0x2006,"SIX-PER-EM",200),(0x200a,"HAIR",100)).enumerate(){
 let y = 485+i*28
 label(36,y+4,[U+#upper(str(cp,base:16))],sz:11)
 label(127,y+4,title,sz:11,col:ink)
 label(255,y+4,str(width),sz:11,col:sea)
 let s = str.from-unicode(cp)
 at(341,y, text(size:24pt)[I#box(fill:rgb("#B2E3D7"))[#s]I])
}
#pagebreak()
#heading(level:1)[Latin and Greek] <p4>
#pagehead(4,"LATIN AND GREEK")
#label(34,68,[Latin and Greek],sz:31,col:ink)
#band(123,[01    UPRIGHT   /   ITALIC   /   BOLD   /   BOLD ITALIC])

#row(156,[ABCDEFGHIJKLMNOPQRSTUVWXYZ   0123456789])
#row(185,[𝑎𝑏𝑐𝑑𝑒𝑓𝑔ℎ𝑖𝑗𝑘𝑙𝑚𝑛𝑜𝑝𝑞𝑟𝑠𝑡𝑢𝑣𝑤𝑥𝑦𝑧   0123456789])
#row(214,[𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙   𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗])
#row(243,[𝒂𝒃𝒄𝒅𝒆𝒇𝒈𝒉𝒊𝒋𝒌𝒍𝒎𝒏𝒐𝒑𝒒𝒓𝒔𝒕𝒖𝒗𝒘𝒙𝒚𝒛])
#band(288,[02    GREEK   /   ALTERNATES])
#row(322,[ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ  ∇ ∂],sz:19)
#row(355,[αβγδεζηθικλμνξοπρστυφχψω  ϵ ϑ ϰ ϕ ϱ ϖ ς],sz:19)
#band(405,[03    GREEK   /   BOLD, ITALIC AND BOLD ITALIC])
#for (i,start) in (0x1d6a8,0x1d6e2,0x1d71c).enumerate(){
 for j in range(2) {
 row(447+i*78+j*32,range(start+j*26,start+j*26+26).map(str.from-unicode).join(""),sz:19)
 }
}
#pagebreak()
#heading(level:1)[Special alphabets] <p5>
#pagehead(5,"SPECIAL ALPHABETS")
#label(34,68,[Special alphabets],sz:31,col:ink)
#band(123,[01    CALLIGRAPHIC])
#eq(163,25,$ cal(A B C D E F G H I J K L M N O P Q R S T U V W X Y Z) $)
#eq(208,25,$ cal(a b c d e f g h i j k l m n o p q r s t u v w x y z) $)
#band(264,[02    SCRIPT])
#eq(304,25,$ scr(A B C D E F G H I J K L M N O P Q R S T U V W X Y Z) $)
#eq(349,25,$ scr(a b c d e f g h i j k l m n o p q r s t u v w x y z) $)
#band(405,[03    FRAKTUR])
#eq(445,25,$ frak(A B C D E F G H I J K L M N O P Q R S T U V W X Y Z) $)
#eq(490,25,$ frak(a b c d e f g h i j k l m n o p q r s t u v w x y z) $)
#band(546,[04    DOUBLE-STRUCK])
#eq(586,25,$ bb(A B C D E F G H I J K L M N O P Q R S T U V W X Y Z) $)
#eq(631,25,$ bb(a b c d e f g h i j k l m n o p q r s t u v w x y z) $)
#pagebreak()
#heading(level:1)[Bold] <p6>
#pagehead(6,"BOLD")
#label(34,68,[#text(weight:"bold")[Bold]],sz:31,col:ink)
#label(389,84,[700   /   600-UNIT CELLS],col:sea)
#band(125,[01    SAME FORMULA   /   23 PT])
#let example = $ x_i^2 + y_i^2 = r_i^2 quad sum_(k=1)^n k = (n(n+1))/2 $
#for (i,w) in ("regular","bold").enumerate(){
 let y=170+i*90
 label(36,y+23,upper(w),col:sea)
 at(102,y,block(width:422pt)[
 #set text(size:23pt,weight:w)
 #show math.equation: set text(weight:w)
 #align(center,example)])
}
#band(343,[02    BOLD FACE   /   DEFAULT VS. EXPLICIT MATH BOLD])
#[
 #set text(weight:"bold")
 #show math.equation: set text(weight:"bold")
 #label(36,394,[DEFAULT],col:sea)
 #label(36,437,[MATH BOLD],col:sea)
 #eq(383,23,$ A x_i alpha Phi quad cal(A L) quad scr(F f) quad frak(g k) $)
 #eq(426,23,$ bold(A x_i alpha Phi quad cal(A L) quad scr(F f) quad frak(g k)) $)
 #eq(475,26,$ bb(0 1 2 3 4 5 6 7 8 9) $,col:sea)
 #band(538,[03    BOLD   /   FOURIER TRANSFORM])
 #eq(584,23,$ hat(f)(xi) = integral_(-infinity)^infinity f(x) e^(-2 pi i x xi) thin dif x $)
]
#pagebreak()
#heading(level:1)[Operators] <p7>
#pagehead(7,"OPERATORS")
#label(34,68,[Operators],sz:31,col:ink)
#band(125,[01    INTEGRAL FAMILY])
#eq(177,24,$ ∫ ∬ ∭ ⨌ quad ∮ ∯ ∰ quad ∱ ∲ ∳ $)
#eq(242,23,$ ⨍ ⨎ ⨏ ⨐ ⨑ ⨒ ⨓ ⨔ ⨕ ⨖ ⨗ ⨘ ⨙ ⨚ ⨛ ⨜ $)
#band(321,[02    LARGE OPERATORS   /   LIMITS])
#eq(370,20,$ ⋃_(i in I) A_i quad ⋂_(j in J) B_j quad ⨁_(k=1)^n V_k quad ⨂_(r=1)^m W_r $)
#eq(466,21,$ ⨃ ⨄ ⨅ ⨆ ⨇ ⨈ ⨉ ⨊ ⨋ ⨝ ⨞ ⨟ ⨠ $)
#band(543,[03    COMPOUND AND REPEATED INTEGRALS])
#eq(596,26,$ ∬ quad ∫ ∫ quad quad ∭ quad ∫ ∫ ∫ quad quad ∯ quad ∮ ∮ $,col:sea)
#pagebreak()
#heading(level:1)[Symbol families] <p8>
#pagehead(8,"SYMBOL FAMILIES")
#label(34,68,[Symbol families],sz:31,col:ink)
#for (i,(title,a,b)) in (
 ("ORDER AND INCLUSION","≤ ⩽ ⩿ ⪁ ⪃ ⪅ ⪇ ⪉ ⪋ ⪍ ⪏ ⪑ ⪓ ⪕ ⪗","⊂ ⪽ ⪿ ⫁ ⫃ ⫅ ⫇ ⫉ ⫋ ⫏ ⫑ ⫓ ⫕ ⫗ ⫘"),
 ("CIRCLES AND SQUARES","⊕ ⦶ ⦷ ⦸ ⦹ ⦺ ⦻ ⦼ ⦾ ⦿ ⧀ ⧁ ⨶ ⨷ ⨸","⊞ ⧄ ⧅ ⧆ ⧇ ⧈ ⧉ ▤ ▥ ▦ ▧ ▨ ▩ ◰ ◱"),
 ("ARROWS AND HARPOONS","← → ↜ ↝ ⇝ ⇜ ⥢ ⥤ ⥮ ⥯ ⇈ ⇊ ⤣ ⤤","⬳ ⟿ ⬷ ⤐ ⬸ ⤑ ⬹ ⤔ ⬺ ⤕ ⬼ ⤗"),
 ("FENCES AND CORNERS","( ) [ ] { } ⟨ ⟩ ⟪ ⟫ ⟦ ⟧ ⦃ ⦄ ⦅ ⦆","⌈ ⌉ ⌊ ⌋ ⌜ ⌝ ⌞ ⌟ ⦑ ⦒ ⟮ ⟯ ⧘ ⧙")
).enumerate(){
 let y=124+140*i
 band(y,title)
 row(y+38,a,sz:21)
 row(y+81,b,sz:21)
}
#pagebreak()
#heading(level:1)[Arrows and fences] <p9>
#pagehead(9,"ARROWS AND FENCES")
#label(34,68,[Arrows and fences],sz:31,col:ink)
#band(125,[01    STRETCH   /   FIXED HEADS AND VARIABLE SHAFTS])
#eq(188,19,$ A xarrow(f) B xarrow(g) C $)
#eq(267,19,$ x in A ∩ B quad stretch(<=>,size:#4em) quad x in A and x in B $)
#row(330,[↦ ⟼ ⟻ ⟽ ⟾ ⟿ ⤎ ⤏ ⤐ ⤑ ⤔ ⤕],sz:21)
#band(388,[02    DELIMITERS   /   GROWING EXPRESSIONS])
#eq(442,20,$ lr(⦃ x/(1+x) ⦄) quad lr(⟮1/(1+x^2)⟯) quad lr(⦅ a/b ⦆) quad lr(⟦sqrt(1+1/x)⟧) $)
#band(553,[03    PAIRED ACCENTS])
#eq(618,19,$ overbracket(x+y+z, s) quad underbracket(a+b+c, t) quad overparen(A B C) quad underparen(D E F) $)
#pagebreak()
#heading(level:1)[Math layout] <p10>
#pagehead(10,"MATH LAYOUT")
#label(34,68,[Math layout],sz:31,col:ink)
#band(123,[01    DELIMITERS   /   MATRICES])
#eq(168,19,$ A = mat(a_11,a_12,a_13; a_21,a_22,a_23; a_31,a_32,a_33) quad det mat(a,b;c,d) = a d - b c $)
#eq(273,17,$ f(x) = cases(x^2 quad & x >= 0, -x quad & x < 0) quad norm(bold(v)) = sqrt(sum_(i=1)^n v_i^2) $)
#band(365,[02    RADICALS   /   SCRIPT LEVELS])
#eq(412,20,$ x_(i_j)^(alpha^2) quad root(3, x+y) quad sqrt(1+1/(1+1/x)) quad lr([ (a+b)/(x+y) ])^2 $)
#band(504,[03    ACCENTS   /   BRACES])
#eq(554,20,$ hat(i) quad tilde(y) quad dot(x) quad dot.double(x) quad arrow(v) quad arrow(A B) quad hat(A B C) $)
#eq(614,19,$ overbrace(x_1 + dots.h + x_n, n) quad underbrace(a + b + c, s) $)
#pagebreak()
#heading(level:1)[Nested structures] <p11>
#pagehead(11,"NESTED STRUCTURES")
#label(34,68,[Nested structures],sz:31,col:ink)
#band(125,[01    CONTINUED FRACTIONS   /   SAMPLE DEVIATION])
#eq(181,18,$ lr({1/(1+x^2/(1+x^4/(1+x^8)))}) quad s = sqrt((sum_(i=1)^n (x_i-overline(x))^2)/(n-1)) $)
#band(326,[02    BLOCK MATRIX   /   PIECEWISE FUNCTION])
#eq(385,17,$ mat(x_(i,j)^(k+1),1/(1+x_i^2); sqrt(1+y_j^2),sum_(r=1)^n r^2) quad f(x)=piecewise((x^2-1)/(x-1) quad & x!=1, 2 quad & x=1) $)
#band(516,[03    OPERATOR VARIANCE   /   NORMALIZED STATE])
#eq(591,16,$ (Delta H)^2 = lr(⟨ psi mid(|) hat(H)^2 mid(|) psi ⟩) - lr(⟨ psi mid(|) hat(H) mid(|) psi ⟩)^2 $,col:sea)
#pagebreak()
#heading(level:1)[Analysis and probability] <p12>
#pagehead(12,"ANALYSIS AND PROBABILITY")
#label(34,68,[Analysis and probability],sz:31,col:ink)
#band(123,[01    GAUSSIAN INTEGRAL])
#eq(174,24,$ integral_(-infinity)^infinity e^(-x^2/2) thin dif x = sqrt(2 pi) $,col:sea)
#band(286,[02    CONDITIONAL PROBABILITY])
#eq(332,21,$ bb(P)(A mid(|) B) = (bb(P)(B mid(|) A) bb(P)(A))/(bb(P)(B)) $)
#band(447,[03    NORMAL DENSITY AND MOMENTS])
#eq(505,19,$ f_X(x) = 1/(sigma sqrt(2 pi)) exp lr(- (x-mu)^2/(2 sigma^2)) $)
#eq(615,18,$ mu = bb(E)[X] quad sigma^2 = bb(E)[X^2]-mu^2 $)
#pagebreak()
#heading(level:1)[Statistical physics] <p13>
#pagehead(13,"STATISTICAL PHYSICS")
#label(34,68,[Statistical physics],sz:31,col:ink)
#band(123,[01    CANONICAL ENSEMBLE   /   BOLTZMANN DISTRIBUTION])
#eq(171,21,$ Z(beta) = sum_i e^(-beta E_i) quad p_i = e^(-beta E_i)/Z $,col:sea)
#eq(251,18,$ beta = 1/(k_"B" T) quad sum_i p_i = 1 $)
#band(320,[02    FREE ENERGY   /   INTERNAL ENERGY   /   ENTROPY])
#eq(372,18,$ F = -k_"B" T ln Z quad U = - (partial ln Z)/(partial beta) $)
#eq(445,19,$ S = -k_"B" sum_i p_i ln p_i = (U-F)/T $)
#band(516,[03    ENERGY FLUCTUATIONS   /   HEAT CAPACITY AT FIXED VOLUME])
#eq(564,18,$ lr(⟨ (Delta E)^2 ⟩) = lr(⟨ E^2 ⟩) - lr(⟨ E ⟩)^2 $)
#eq(624,19,$ C_V = lr( ( (partial U)/(partial T) ) )_V = (lr(⟨ (Delta E)^2 ⟩))/(k_"B" T^2) $,col:sea)
#pagebreak()
#heading(level:1)[Optical sizes] <p14>
#pagehead(14,"OPTICAL SIZES")
#label(34,68,[Optical sizes],sz:31,col:ink)
#band(124,[01    TEXT, SCRIPT AND SCRIPTSCRIPT   /   100%, 70%, 54%])
#eq(184,42,$ H_(H_H) quad x_(i_j)^(n^2) quad a_(k+1)^(m-1) $)
#band(316,[02    UNIFORM ITALIC OFFSETS])
#eq(378,32,$ x_i^2 quad f_i^2 quad A_i^2 quad T_i^2 quad V_i^2 quad alpha_i^2 $)
#band(484,[03    INLINE MATH   /   10, 13 AND 16 PT])
#for (i,sz) in (10,13,16).enumerate(){
 at(36,535+48*i,text(size:sz*1pt)[Let $x_k in bb(R)^n$ and $A_(i j) = sum_(k=1)^N x_(k i) x_(k j)$.])
}
#pagebreak()
#heading(level:1)[Using JBM Math] <p15>
#pagehead(15,"USING JBM MATH")
#label(34,68,[Using JBM Math],sz:31,col:ink)
#band(125,[01    TYPST])
#row(164,"#show math.equation: set text(font: \"JBM Math\")",sz:14)
#row(200,"$ cal(F) quad scr(F) quad frak(F) quad bb(F) $",sz:14)
#eq(248,31,$ cal(F) quad scr(F) quad frak(F) quad bb(F) $,col:sea)
#band(324,[02    LUALATEX   /   UNICODE-MATH])
#row(365,"\\usepackage{unicode-math}",sz:14)
#row(400,"\\setmathfont{JBMMath-Regular.ttf}",sz:14)
#row(435,"\\setmathfont[range={cal,bfcal},StylisticSet=2]",sz:14)
#row(463,"  {JBMMath-Regular.ttf}",sz:14)
#band(526,[03    COMPANION FILES])
#for (i,(file,detail)) in (("Atlas.pdf","Unicode coverage"),("Review.pdf","Symbol comparisons"),("README.md","Build and layout notes")).enumerate(){
 label(36,573+34*i,file,sz:13,col:sea)
 label(219,573+34*i,detail,sz:13,col:ink)
}