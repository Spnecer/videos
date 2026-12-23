from pathlib import Path
import os
destination = Path(os.environ.get("D","../../docs/6g"))
html = Path("guide.in").read_text(encoding="utf-8")
data = Path("guide.json").read_text(encoding="utf-8")
(destination/"index.html").write_text(html.replace("__DATA__", data),encoding="utf-8")
