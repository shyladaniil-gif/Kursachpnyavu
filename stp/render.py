import sys, typst
src, out = sys.argv[1], sys.argv[2]
ppi = float(sys.argv[3]) if len(sys.argv) > 3 else 100
fmt = "png" if out.endswith(".png") else "pdf"
kw = {"ppi": ppi} if fmt == "png" else {}
typst.compile(src, output=out, format=fmt, root="..", font_paths=["fonts"], **kw)
print("ok", out)
