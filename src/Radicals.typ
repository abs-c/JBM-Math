#set page(width:560pt,height:auto,margin:15pt)
#set text(font:"JBM Math",fallback:false)
#show math.equation: set text(font:"JBM Math",fallback:false)
#for sz in (9pt,11pt,13pt,17pt,22pt,28pt) {
 set text(size:sz)
 $ sqrt(x) quad sqrt(a^2+b^2) quad sqrt(1/(x+1)) quad sqrt(1+1/(x+1/y)) $
}
$ sqrt(mat(1;2;3;4;5;6;7;8;9;10;11;12;13;14)) $
