from pathlib import Path

root = Path(r"C:\Users\geret\OneDrive\Escritorio\diagramas")
src_file = root / "from PIL import Image, ImageDraw, ImageF.py"

src = src_file.read_text(encoding="utf-8")

lines = src.splitlines()
cut = next(i for i, l in enumerate(lines) if l.startswith("output_funcional"))
exec_code = "\n".join(lines[:cut])

ns = {"__file__": str(src_file)}
exec(compile(exec_code, str(src_file), "exec"), ns)

output_png = root / "diagrama_conexiones_ranviewer_replicado.png"
output_pdf = root / "diagrama_conexiones_ranviewer_replicado2.pdf"

pdf_path, png_path = ns["build_pdf_replica"](str(output_pdf), str(output_png))
print("PNG:", png_path)
print("PDF:", pdf_path)
