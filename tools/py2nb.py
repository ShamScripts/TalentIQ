"""Convert a py-percent script (# %% / # %% [markdown]) into an .ipynb and optionally execute it."""
import sys
from pathlib import Path
import nbformat
from nbclient import NotebookClient


def convert(src: Path, dst: Path, execute: bool, cwd: Path) -> None:
    cells, kind, buf = [], None, []

    def flush():
        if kind is None:
            return
        text = "\n".join(buf).strip("\n")
        if kind == "md":
            text = "\n".join(l[2:] if l.startswith("# ") else l.lstrip("#") for l in text.splitlines())
            cells.append(nbformat.v4.new_markdown_cell(text))
        elif text:
            cells.append(nbformat.v4.new_code_cell(text))

    for line in src.read_text(encoding="utf-8").splitlines():
        if line.startswith("# %%"):
            flush(); buf = []
            kind = "md" if "[markdown]" in line else "code"
        else:
            buf.append(line)
    flush()
    nb = nbformat.v4.new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    if execute:
        NotebookClient(nb, timeout=1200, kernel_name="python3", resources={"metadata": {"path": str(cwd)}}).execute()
    nbformat.write(nb, dst)
    print(f"wrote {dst} ({len(cells)} cells, executed={execute})")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    for arg in sys.argv[1:]:
        s = Path(arg).resolve()
        convert(s, s.with_suffix(".ipynb"), True, root)
