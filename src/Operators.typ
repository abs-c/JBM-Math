#set page(width:600pt,height:auto,margin:23pt,fill:rgb("#fcfbf6"))
#set text(font:"JBM Math",size:28pt,fill:rgb("#122634"),fallback:false)
#show math.equation: set text(font:"JBM Math",fallback:false)
#let band(s) = block(above:18pt,below:12pt,width:100%)[#text(size:10pt,fill:rgb("#006e64"),s)]
#text(size:15pt)[JBM MATH #h(1fr) #sys.inputs.at("version",default:"0.260")]
#band("01    INLINE    /    BASE GLYPHS")
#align(center)[∑∏∐∫∮⋀⋁⋂⋃⨀⨁⨂⨃⨄⨅⨆⨇⨈⨉⨊⨋⨝⨞⨟⨠⨡] 
#band("02    DISPLAY    /    LARGE OPERATORS")
#set text(size:21pt)
$ ∑ ⅀ ∏ ∐ ∫ ∮ ⋀ ⋁ ⋂ ⋃ ⨀ ⨁ ⨂ $
$ ⨃ ⨄ ⨅ ⨆ ⨇ ⨈ ⨉ ⨊ ⨋ ⨝ ⨞ ⨟ ⨠ $
$ ⟕ ⟖ ⟗ ⟘ ⟙ ⧸ ⧹ ⨡ ⫼ ⫿ $
#band("03    WEIGHT    /    LIMITS AND COUNTERS")
$ sum_(i=1)^n x_i quad product_(k=1)^m a_k quad ⨁_(j in J) V_j quad ⨋_D f(x) dif x $
#band("04    CALLIGRAPHIC    /    SCRIPT    /    FRAKTUR")
#set text(size:28pt)
$ cal(F f g H L k) quad scr(F f g H L k) quad frak(F f g H L k) $
$ bold(cal(F f g H L k)) quad bold(scr(F f g H L k)) quad bold(frak(F f g H L k)) $
#band("05    IN CONTEXT")
$ f(x) quad cal(f)(x) quad scr(f)(x) quad frak(k) subset frak(g) $
#band("06    REDUCED PLANCK CONSTANT    /    DEFAULT AND SS03")
#align(center)[ℎ  ℏ  ℏω #h(1em) #text(features:("ss03",))[ℎ  ℏ  ℏω]]
#set text(size:22pt)
$ i ℏ (partial psi)/(partial t) = hat(H) psi quad E=ℏ omega quad ℏ^2/(2m) $
