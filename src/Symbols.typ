#set page(width:600pt,height:auto,margin:26pt,fill:rgb("#fcfbf6"))
#set text(font:"JBM Math",size:26pt,fill:rgb("#122634"),fallback:false)
#show math.equation: set text(font:"JBM Math",fallback:false)
#let band(s) = block(above:18pt,below:12pt,width:100%)[#text(size:10pt,fill:rgb("#006e64"),s)]
#text(size:15pt)[JBM MATH #h(1fr) #sys.inputs.at("version",default:"0.260")]
#band("01    ARROWS AND HARPOONS")
#align(center)[↾ ↿ ⇃ ⇂ ↼ ↽ ⇀ ⇁ ⇋ ⇌ → ↑ ⇑ ⇓ ⇕]
$ A ⇋ B quad A ⇌ B quad stretch(⇑,size:#2.5em) a/b stretch(⇓,size:#2.5em) quad stretch(↑,size:#2.5em) a/b stretch(↓,size:#2.5em) $
#band("02    ENCLOSED OPERATORS")
#align(center)[⊕ ⊖ ⊗ ⊘ ⊙ ⊚ ⊛ ⊜ ⊝ ⊞ ⊟ ⊠ ⊡]
#band("03    WEIGHT ACROSS FAMILIES")
#align(center)[∪ ⊎ ⊓ ⊔ ∧ ∨ ∩ ⋂ ⋃ ⨃ ⨄ ∑ ⅀ ⨋]
#align(center)[≤ ⩽ ⊆ ⊇ ⊊ ≺ ⪯ ≼ ⋈ ⋉ ⋊ ⋋ ⋌ ∊ ∈]
#band("04    SCRIPT AND BLACKLETTER    /    REGULAR AND BOLD")
#align(center)[#text(size:44pt)[$ scr(e f g) quad bold(scr(e f g)) quad frak(j k l) quad bold(frak(j k l)) $]]
$ f_i^2 quad cal(f)_i^2 quad scr(f)_i^2 quad X_(scr(f)) quad scr(f)(x) quad bold(scr(f))(z) $
#band("05    SERIES AND INTEGRALS")
#set text(size:19pt)
$ sum_(j=1)^n integral_0^1 f_j(x) dif x = integral_0^1 sum_(j=1)^n f_j(x) dif x $
$ ∫ ∬ ∭ ∮ ∯ ∰ quad ∱ ∲ ∳ ⨐ ⨒ ⨕ ⨖ $
