#!/usr/bin/env python3
"""Convierte una transcripción semipaleográfica del OSTA (Hispanic Seminary) en un TEI mínimo que lee build_obra.py:
un <pb n="folio"/> por folio y un renglón del manuscrito por línea.

Uso: python3 scripts/osta_a_tei.py <TEXT.ALX.txt> datos/osta/alexandre.tei.xml
Origen: https://github.com/hispanicseminary/OSTA (CC BY-NC-SA 4.0). Etiquetas: ver el README de ese repositorio.

Qué hace con cada marca:
  <n> <<i>>            abreviatura: se desarrolla sin señalarla
  [x] [^x] [^2#x] [*x] enmienda del editor, agregado del copista o de otra mano, reconstrucción: se incluye el texto
  (x) (^x)             supresión del editor o del copista: se omite
  [??]                 ilegible: se deja a la vista
  & ⅋ -> ⁊    ƽ -> z    c' c['] -> ç    ¶ se conserva (marca de copla)
  {RUB.} {LAT.} {CB.}  se conserva el contenido
  {GL.} {CW.} {HD.} {RMK.} {MIN.} {ILL.} {BLNK.} {IN.}  se omiten (glosa marginal, reclamo, encabezado, etc.)
  palabra partida al final del renglón («muer-/te»): se une en el primer renglón
"""
import html, re, sys

OMITIR = ("RMK", "CW", "HD", "GL", "MIN", "ILL", "BLNK", "IN", "SG")

def quitar_etiquetas(t):
    """Resuelve las llaves anidadas; conserva los saltos de renglón de lo omitido solo si no eran de la etiqueta."""
    out, pila, i = [], [], 0
    while i < len(t):
        if t[i] == "{":
            m = re.match(r"\{=?([A-Z]+)\d*=?\.?:?", t[i:])
            if not m: raise SystemExit("Etiqueta desconocida: %r" % t[i:i+30])
            pila.append(m.group(1) in OMITIR); i += m.end(); continue
        if t[i] == "}":
            if not pila: raise SystemExit("Llave de cierre sin apertura cerca de: %r" % t[max(0, i-40):i])
            pila.pop(); i += 1; continue
        if not any(pila): out.append(t[i])
        i += 1
    if pila: raise SystemExit("Quedaron etiquetas sin cerrar")
    return "".join(out)

def limpiar(l):
    l = re.sub(r"[<>]", "", l)
    l = re.sub(r"\[(\?+)\]", "\x01\\1\x02", l)             # ilegible: se protege
    l = re.sub(r"\([^()]*\)", "", l)                       # supresiones
    l = l.replace("c[']", "ç").replace("c'", "ç")
    l = re.sub(r"\[\s*\]", " ", l)
    l = re.sub(r"\[(\*|\^?(\d*#)?)", "", l).replace("]", "")
    l = l.replace("\x01", "[").replace("\x02", "]")
    l = re.sub(r"[&⅋]", " ⁊ ", l).replace("ƽ", "z").replace("¶", " ¶ ")
    return " ".join(l.split())

def convertir(texto):
    texto = quitar_etiquetas(re.sub(r"\[fol\. ([^\]]+)\]", "\x03\\1\x04", texto).replace("\x03", "\n\x03"))
    folios = []
    for l in texto.split("\n"):
        m = re.match(r"\x03(.+?)\x04", l)
        if m: folios.append((m.group(1), [])); continue
        l = limpiar(l)
        if l and folios: folios[-1][1].append(l)
    for _, ls in folios:
        for i, l in enumerate(ls):
            l = ls[i]
            if l.endswith("-") and i + 1 < len(ls):
                pal, _, resto = ls[i+1].partition(" ")
                l, ls[i+1] = l[:-1] + pal, resto
            ls[i] = re.sub(r"(\w)-(\w)", r"\1\2", l)
        ls[:] = [l for l in ls if l and l != "¶"]
    return [(n, ls) for n, ls in folios if ls]

if __name__ == "__main__":
    folios = convertir(open(sys.argv[1], encoding="utf-8").read())
    with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<TEI xmlns="http://www.tei-c.org/ns/1.0">\n<teiHeader><fileDesc>'
                "<titleStmt><title>Libro de Alexandre (ms. O: BNE, VITR/5/10)</title><respStmt><resp>transcripción</resp><name>Ivy A. Corfis</name></respStmt></titleStmt>"
                '<publicationStmt><p>Adaptado de TEXT.ALX.txt, Old Spanish Textual Archive, Hispanic Seminary of Medieval Studies. '
                'CC BY-NC-SA 4.0. https://github.com/hispanicseminary/OSTA</p></publicationStmt>'
                "<sourceDesc><p>Madrid, Biblioteca Nacional de España, VITR/5/10</p></sourceDesc></fileDesc></teiHeader>\n<text><body>\n")
        for n, ls in folios:
            f.write('<pb n="%s"/>\n' % n + "".join(html.escape(l, quote=False) + "\n" for l in ls))
        f.write("</body></text>\n</TEI>\n")
    print("folios:", len(folios), "| renglones:", sum(len(l) for _, l in folios))
