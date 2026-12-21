#set page(width:auto,height:auto,margin:18pt,fill:rgb("#fcfbf6"))
#set text(font:"JBM Math",size:33pt,fill:rgb("#122634"),fallback:false)
#show math.equation: set text(font:"JBM Math")
#let test()=[
#align(center)[#text(size:56pt)[𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡]]
𝔸𝔹ℂ𝔻𝔼𝔽𝔾ℍ𝕀𝕁𝕂𝕃𝕄ℕ𝕆ℙℚℝ𝕊𝕋𝕌𝕍𝕎𝕏𝕐ℤ \
𝕒𝕓𝕔𝕕𝕖𝕗𝕘𝕙𝕚𝕛𝕜𝕝𝕞𝕟𝕠𝕡𝕢𝕣𝕤𝕥𝕦𝕧𝕨𝕩𝕪𝕫
]
#let proof(w) = block[
#set text(weight:w)
#show math.equation: set text(weight:w)
#text(size:13pt,fill:rgb("#006e64"))[JBM MATH   /   #upper(w)]
#test()
#align(center)[#set text(size:24pt)
$ x_i^2 + y_j^2 = z^2 quad alpha beta gamma quad scr(F) cal(L) frak(g) quad sum_(k=0)^n k quad integral_0^1 x^2 dif x $ 
$ A_(bb(3689)) quad x_(i_(bb(3689))) quad sqrt((a+b)/c) quad a <= b => f(a) <= f(b) $]
]
#proof("regular")
#line(length:510pt,stroke:0.6pt+rgb("#a7beb9"))
#proof("bold")
