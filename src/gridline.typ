#let piecewise(..rows, gap: 0.48em, size: 95%) = math.lr(
  math.brace.l + math.cases(..rows, delim: none, gap: gap),
  size: size,
)
#let xarrow(label, size: 5em, inset: 0.14em) = {
  let shaft = math.stretch(math.arrow.r, size: size)
  let shift = inset
  $shaft^#move(dy: shift, $script(#label)$)$
}
