// ГОСТ-оформление листа: рамка (20/5/5/5 мм) и основная надпись 185×55 мм
// по СТП 01-2024, рис. 3.1 — пропорции сняты с образца ГУИР.550503.001 РР.
// Линии выполнены тонкими прямоугольниками: так в PDF сохраняется текстовый слой.

#let _pt = 1pt
// горизонтальный отрезок
#let _h(x1, x2, y, t: 0.5) = place(
  dx: x1 * 1mm, dy: y * 1mm,
  rect(width: (x2 - x1) * 1mm, height: t * _pt, fill: black),
)
// вертикальный отрезок
#let _v(y1, y2, x, t: 0.5) = place(
  dx: x * 1mm, dy: y1 * 1mm,
  rect(width: t * _pt, height: (y2 - y1) * 1mm, fill: black),
)

/// Лист w×h мм с рамкой и основной надписью.
#let sheet(
  body,
  w: 420, h: 297,
  designation: "",
  title1: "",
  title2: "",
  liter: "Т",
  sheets: "—",
  doc-dev: "",
  doc-check: "",
  doc-tcheck: "",
  doc-rev: "",
  doc-ncheck: "",
  doc-appr: "",
  doc-org: "ЭВМ, гр. 550503",
  top-label: none,
  body-x: 21.5,
  body-y: none,
) = {
  set page(width: w * 1mm, height: h * 1mm, margin: 0pt, fill: white)
  set text(font: ("GOST type B", "Liberation Serif"), size: 3.5mm)
  // левый нижний угол основной надписи
  let bx = w - 5 - 185
  let by = h - 5 - 55
  place(top + left, dx: 0mm, dy: 0mm, box(width: w * 1mm, height: h * 1mm, {
    // ---------------- рамка ----------------
    _h(20, w - 5, 5, t: 0.7)
    _h(20, w - 5, h - 5, t: 0.7)
    _v(5, h - 5, 20, t: 0.7)
    _v(5, h - 5, w - 5, t: 0.7)

    // ---------------- поле чертежа ----------------
    let body-dy = if body-y != none { body-y * 1mm } else if top-label != none { 11.5mm } else { 6.5mm }
    place(dx: body-x * 1mm, dy: body-dy, body)

    // ---------------- основная надпись ----------------
    let X(v) = bx + v
    let Y(v) = by + v
    // горизонтальные линии
    _h(X(0), X(185), Y(0), t: 1.0)
    _h(X(0), X(65), Y(5))
    _h(X(0), X(65), Y(10))
    _h(X(0), X(65), Y(15))
    _h(X(65), X(185), Y(15), t: 1.0)
    _h(X(0), X(65), Y(20), t: 1.0)
    _h(X(135), X(185), Y(20), t: 1.0)
    _h(X(0), X(65), Y(25), t: 1.0)
    _h(X(0), X(65), Y(30))
    _h(X(0), X(65), Y(35))
    _h(X(135), X(185), Y(35), t: 1.0)
    _h(X(0), X(65), Y(40))
    _h(X(65), X(185), Y(40), t: 1.0)
    _h(X(0), X(65), Y(45))
    _h(X(0), X(65), Y(50))
    _h(X(0), X(65), Y(55), t: 1.0)
    // вертикальные линии
    _v(Y(0), Y(55), X(0), t: 1.0)
    _v(Y(0), Y(55), X(17), t: 1.0)
    _v(Y(0), Y(55), X(40), t: 1.0)
    _v(Y(0), Y(55), X(55), t: 1.0)
    _v(Y(0), Y(55), X(65), t: 1.0)
    _v(Y(15), Y(55), X(135), t: 1.0)
    _v(Y(15), Y(35), X(150), t: 1.0)
    _v(Y(35), Y(40), X(155), t: 1.0)
    _v(Y(15), Y(35), X(167), t: 1.0)

    // ---------------- графы ----------------
    let g(x, y, ww, hh, content, size: 3.5mm) = place(
      dx: X(x) * 1mm, dy: Y(y) * 1mm,
      box(width: ww * 1mm, height: hh * 1mm,
          align(center + horizon, text(size: size, content))),
    )
    g(0, 0, 185, 5, designation)
    g(0, 20, 6, 5, "Изм.", size: 3.2mm)
    g(6, 20, 11, 5, "Лист", size: 3.2mm)
    g(17, 20, 17, 5, "№ докум.", size: 3.2mm)
    g(40, 20, 15, 5, "Подп.", size: 3.2mm)
    g(55, 20, 10, 5, "Дата", size: 3.2mm)
    g(0, 25, 17, 5, "Разраб.", size: 3.2mm)
    g(0, 30, 17, 5, "Пров.", size: 3.2mm)
    g(0, 35, 17, 5, "Т. контр.", size: 3.2mm)
    g(0, 40, 17, 5, "Реценз.", size: 3.2mm)
    g(0, 45, 17, 5, "Н. контр.", size: 3.2mm)
    g(0, 50, 17, 5, "Утв.", size: 3.2mm)
    g(17, 25, 23, 5, doc-dev)
    g(17, 30, 23, 5, doc-check)
    g(17, 35, 23, 5, doc-tcheck)
    g(17, 40, 23, 5, doc-rev)
    g(17, 45, 23, 5, doc-ncheck)
    g(17, 50, 23, 5, doc-appr)
    g(135, 15, 15, 5, "Лит.", size: 3.2mm)
    g(150, 15, 17, 5, "Масса", size: 3.2mm)
    g(167, 15, 18, 5, "Масштаб", size: 3.2mm)
    g(135, 20, 15, 15, liter, size: 5mm)
    g(135, 35, 20, 5, "Лист", size: 3.2mm)
    g(155, 35, 30, 5, "Листов " + sheets, size: 3.2mm)
    g(65, 20, 70, 10, title1, size: 5mm)
    g(65, 30, 70, 10, title2, size: 5mm)
    g(65, 40, 120, 15, doc-org, size: 5mm)

    // дополнительная графа с обозначением (правый верхний угол рамки)
    if top-label != none {
      let lx = w - 5 - 185
      _h(lx, lx + 185, 5, t: 0.7)
      _h(lx, lx + 185, 10, t: 0.7)
      _v(5, 10, lx, t: 0.7)
      _v(5, 10, lx + 85, t: 0.7)
      _v(5, 10, lx + 185, t: 0.7)
      place(dx: lx * 1mm, dy: 5mm,
        box(width: 85mm, height: 5mm,
            align(center + horizon, text(size: 5mm, top-label))))
      place(dx: (lx + 85) * 1mm, dy: 5mm,
        box(width: 100mm, height: 5mm,
            align(center + horizon, text(size: 4.5mm, "Лист 1 из 1"))))
    }
  }))
}
