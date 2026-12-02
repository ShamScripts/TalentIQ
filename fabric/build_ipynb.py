"""Convert the Fabric starter notebooks (py-percent) into .ipynb files ready to import into a Fabric workspace.
The '# %run _common' placeholder becomes a real '%run _common' cell (Fabric notebook magic)."""
from pathlib import Path
import nbformat

NB = Path(__file__).resolve().parent / "notebooks"
for src in sorted(NB.glob("*.py")):
    cells, kind, buf = [], None, []

    def flush():
        text = "\n".join(buf).strip("\n")
        if kind == "md":
            cells.append(nbformat.v4.new_markdown_cell("\n".join(l[2:] if l.startswith("# ") else l.lstrip("#") for l in text.splitlines())))
        elif kind == "code" and text:
            if text.strip().startswith("# %run _common"):
                text = "%run _common"
            cells.append(nbformat.v4.new_code_cell(text))

    for line in src.read_text(encoding="utf-8").splitlines():
        if line.startswith("# %%"):
            flush(); buf = []; kind = "md" if "[markdown]" in line else "code"
        else:
            buf.append(line)
    flush()
    nb = nbformat.v4.new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {"name": "synapse_pyspark", "display_name": "Synapse PySpark", "language": "python"}
    nbformat.write(nb, src.with_suffix(".ipynb"))
    print("wrote", src.with_suffix(".ipynb").name, len(cells), "cells")
