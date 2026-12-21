#set page(width:610pt,height:auto,margin:28pt,fill:rgb("#fcfbf6"))
#set text(font:"JBM Math",size:24pt,fill:rgb("#122634"),fallback:false)
#show math.equation: set text(font:"JBM Math",fallback:false)
#let band(s) = block(above:14pt,below:10pt,width:100%)[#text(size:10pt,fill:rgb("#006e64"),s)]
#text(size:15pt)[JBM MATH #h(1fr) #sys.inputs.at("version",default:"0.260")]
#band("01    SCRIPT    /    LOWERCASE F")
#align(center)[#text(size:48pt)[$ scr(e f g) quad bold(scr(e f g)) quad scr(f)(x) $]]
$ f_i^2 quad cal(f)_i^2 quad scr(f)_i^2 quad X_(scr(f)) quad scr(F) : X -> Y $
#band("02    ARROWS    /    SHARED TERMINALS")
#align(center)[← → ↜ ↝ ⇝ ⇜ ⥢ ⥤ ⥮ ⥯ ⇈ ⇊ ⤣ ⤤ ⤥ ⤦]
#align(center)[⬳ ⟿ ⬷ ⤐ ⬸ ⤑ ⬹ ⤔ ⬺ ⤕ ⬼ ⤗]
#band("03    INEQUALITIES AND SETS")
#align(center)[≤ ⩽ ⩿ ⪁ ⪃ ⪅ ⪇ ⪉ ⪋ ⪍ ⪏ ⪑ ⪓ ⪕ ⪗ ⪙ ⪛]
#align(center)[⊂ ⪽ ⪿ ⫁ ⫃ ⫅ ⫇ ⫉ ⫋ ⫏ ⫑ ⫓ ⫕ ⫗ ⫘]
#band("04    CIRCLES AND SQUARES")
#align(center)[⊕ ⦶ ⦷ ⦸ ⦹ ⦺ ⦻ ⦼ ⦾ ⦿ ⧀ ⧁ ⨶ ⨷ ⨸]
#align(center)[⊞ ⧄ ⧅ ⧆ ⧇ ⧈ ⧉ ▤ ▥ ▦ ▧ ▨ ▩ ◰ ◱ ◲ ◳]
#band("05    GROWING FENCES    /    ACCENTS")
#set text(size:20pt)
$ lr(⦃ x/(1+x) ⦄) quad lr(⦅ a/b ⦆) quad lr(⦑1/(1+1/x)⦒) quad lr(⟮ (u+v)/2 ⟯) quad lr(⧘a/b⧙) $
$ overbracket(x+y+z, n) quad underbracket(a+b+c, m) quad arrow(A B C) quad hat(scr(f)) $
