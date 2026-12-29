"""Container entry point. No expected values or evaluator code enter the worker."""
import importlib
import json
from pathlib import Path
import sys
import tempfile

data = json.load(sys.stdin)
with tempfile.TemporaryDirectory() as workspace:
    for name in ("exporter.py", "humps/main.py", "humps/__init__.py"):
        path = Path(workspace) / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(data["sources"][name], encoding="utf-8")
    sys.path.insert(0, workspace)
    try:
        export = importlib.import_module("exporter").export_record
        outputs = [export(record) for record in data["inputs"]]
        body = json.dumps({"outputs": outputs}, allow_nan=False)
    except BaseException as error:
        body = json.dumps({"error": type(error).__name__})
    print(body)
