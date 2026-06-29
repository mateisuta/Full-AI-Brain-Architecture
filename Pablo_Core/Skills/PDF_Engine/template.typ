#let project(title: "", author: "", body) = {
  set document(author: author, title: title)
  set page(paper: "us-letter", numbering: "1", number-align: center)
  set text(font: "Linux Libertine", size: 11pt, lang: "en")
  set heading(numbering: "1.1")

  // Title row
  align(center)[
    #block(text(weight: 700, 1.75em, title))
    #v(1em, weak: true)
    #block(text(author))
  ]

  // Main body
  set par(justify: true, leading: 0.52em)
  
  show heading: it => box(width: 100%)[
    #v(0.5em)
    #text(1.2em, weight: "bold")[#it.body]
    #v(0.3em)
  ]

  body
}
