#set page(width:560pt,height:auto,margin:32pt,fill:rgb("#fcfbf6"))
#set text(font:"JBM Math",size:12pt,fill:rgb("#122634"),fallback:false)
#show math.equation: set text(font:"JBM Math",fallback:false)
#let sea=rgb("#006e64")
#let section(t) = block(above:12pt,below:9pt,width:100%)[#line(length:100%,stroke:0.5pt+rgb("#b6c8c5"))
#v(4pt)
#text(fill:sea,size:10pt,t)]
#text(fill:sea)[JBM MATH #h(1fr) #sys.inputs.at("version",default:"0.260")]
#v(18pt)
#text(size:30pt)[Optical weights]
#section("01   ITALIC BASES    /    PAIRED SCRIPTS")
#align(center)[#set text(size:30pt)
$ x_i^2 f_i^2 T_i^2 A_i^2 V_i^2 W_i^2 y_i^2 alpha_i^2 $]
#section("02   TWO LEVELS    /    REGULAR AND BOLD")
#align(center)[#set text(size:25pt)
$ x_(i_j)^(n^2) quad H_(H_H) quad a_(k+1)^(m-1) quad bold(x_(i_j)^(n^2)) quad bold(H_(H_H)) $]
#section("03   LETTERFORMS    /    18 PT")
#align(center)[#set text(size:18pt)
$ A_(i j f 8) quad B_(alpha beta gamma) quad C_(scr(e f g)) quad D_(cal(A B C)) quad X_(bb(R)^n) quad V_(frak(g)) $]
#section("04   RUNNING TEXT    /    10, 12 AND 15 PT")
#for sz in (10,12,15) {
 block(above:12pt)[#set text(size:sz*1pt)
 Let $x_k in bb(R)^n$ and $A_(i j) = sum_(k=1)^N x_(k i) x_(k j)$. Then $A = A^T$.]
}
#section("05   DISPLAY    /    20 PT")
#align(center)[#set text(size:20pt,fill:sea)
$ sigma_n^2 = 1/n sum_(i=1)^n (x_i - overline(x)_n)^2 quad a_(n+1) = (a_n + x/a_n)/2 $]
