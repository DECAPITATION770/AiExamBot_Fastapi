import polib
from pathlib import Path

BASE_DIR = Path("locales")

for lang_dir in BASE_DIR.iterdir():
    lc = lang_dir / "LC_MESSAGES"
    if not lc.exists():
        continue

    for po_file in lc.glob("*.po"):
        mo_file = po_file.with_suffix(".mo")
        po = polib.pofile(po_file)
        po.save_as_mofile(mo_file)
        print(f"Compiled: {po_file} -> {mo_file}")
