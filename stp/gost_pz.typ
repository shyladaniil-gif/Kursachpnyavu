// Пояснительная записка по СТП 01-2024 (БГУИР), приложение Л.
// A4, поля 30/15/20/20 мм; Tinos 14 пт (метрический аналог Times New Roman);
// интервал ровно 18 пт; абзацный отступ 12,5 мм; выравнивание по ширине;
// номер страницы — внизу справа, 10 мм от нижнего края листа.
//
// Использование (см. build_pz_pdf.py):
//   #import "/stp/gost_pz.typ": *
//   #show: pz
//   ... содержимое записки ...

#let pz(body) = {
  set document(title: "Пояснительная записка", author: "Д. Р. Шило")
  set page(
    paper: "a4",
    margin: (left: 30mm, right: 15mm, top: 20mm, bottom: 20mm),
    footer-descent: 10mm,
    footer: context {
      // титул, реферат и задание не нумеруются
      let n = counter(page).get().first()
      if n > 3 { align(right, text(size: 14pt, str(n))) }
    },
  )
  set text(font: ("Tinos", "Times New Roman", "Liberation Serif"), size: 14pt, lang: "ru")
  set par(
    justify: true,
    leading: 8.8pt,   // 14 пт Tinos + 8,8 пт = ровно 18 пт между строками
    first-line-indent: (amount: 12.5mm, all: true),
    spacing: 18pt,
    linebreaks: "optimized",
  )

  // ---------------- заголовки ----------------
  set heading(numbering: none)
  show heading: set par(first-line-indent: 0mm, justify: false)
  show heading: set text(hyphenate: false, weight: "bold", size: 14pt)

  // раздел: с новой страницы, слева с абзацного отступа
  show heading.where(level: 1): it => {
    pagebreak(weak: true)
    block(width: 100%, above: 0pt, below: 18pt, sticky: true, it.body)
  }
  // подраздел: полужирный, с абзацного отступа, с отбивкой сверху
  show heading.where(level: 2): it => block(width: 100%, above: 18pt, below: 12pt, sticky: true, it.body)

  body
}

// ---------------- заголовки ----------------
// раздел: ПРОПИСНЫМИ, полужирный
#let section(title) = heading(level: 1, upper(title))
// подраздел: полужирный, обычный регистр
#let subsection(title) = heading(level: 2, title)
// структурный элемент (СОДЕРЖАНИЕ, ВВЕДЕНИЕ, ПРИЛОЖЕНИЕ …): по центру
#let center-section(title) = heading(level: 1, align(center, text(weight: "bold", title)))

// ---------------- содержание ----------------
// элемент содержания: заголовок — номера страницы, между ними отточие
#let _toc-entry(it) = link(it.element.location(), block(width: 100%, {
  set text(weight: 400, size: 14pt)
  set par(first-line-indent: 0mm, justify: false)
  grid(
    columns: (auto, 1fr, auto),
    gutter: 6pt,
    align: (left, center + horizon, right),
    {
      show text: set text(weight: 400)
      it.body()
    },
    text(fill: luma(0), repeat(".", gap: 0.45em)),
    it.page(),
  )
}))

#let toc() = {
  outline(
    title: align(center, text(weight: "bold", size: 14pt, "СОДЕРЖАНИЕ")),
    depth: 2,
    indent: n => if n <= 1 { 0mm } else { 5mm },
  )
  pagebreak(weak: true)
}

// ---------------- подпись таблицы ----------------
#let table-caption(body) = block(above: 12pt, below: 4pt, sticky: true, {
  par(first-line-indent: 0mm, justify: false, body)
})

// ---------------- таблица ----------------
#let data-table(cols, rows) = block(above: 0pt, below: 6pt, {
  set text(size: 12pt)
  set par(leading: 4.8pt, first-line-indent: 0mm, justify: false, spacing: 0pt)
  // первая строка — шапка: повторяется при переносе таблицы на новую страницу
  table(
    columns: cols,
    stroke: 0.5pt,
    inset: (x: 1.6mm, y: 0.7mm),
    align: (col, row) => if col == 0 or row == 0 { center } else { left },
    table.header(..rows.at(0).map(c => text(c))),
    ..rows.slice(1).flatten().map(c => text(c)),
  )
})

// ---------------- приложение ----------------
// А, Б, … — заголовок приложения: «ПРИЛОЖЕНИЕ А», «(обязательное)», название
#let appendix(letter, title, body) = {
  center-section("ПРИЛОЖЕНИЕ " + letter)
  align(center, par(first-line-indent: 0mm, justify: false, "(обязательное)"))
  align(center, text(weight: "bold", title))
  v(18pt)
  body
}

// полноформатный лист А3 (диаграмма/схема с рамкой и штампом) — как в примере:
// сначала страница А4 с заголовком приложения, затем сам лист
#let a3-sheet(path) = page(width: 420mm, height: 297mm, margin: 0pt, footer: none, header: none)[
  #image(path, width: 420mm, height: 297mm)
]

// подпись рисунка
#let figure-caption(body) = {
  par(first-line-indent: 0mm, justify: false, align(center, body))
}
