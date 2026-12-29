# IO adapter. It calls the SAME pure predicate that appears in P.step.
import Base
import ./policy.bend as P

def identify(path: String) -> P.Target:
  match path:
    case "qa/acceptance.json":
      P.SnapshotFile{}
    case "exporter.py":
      P.ExportFile{}
    case "humps/main.py":
      P.MainFile{}
    case "humps/__init__.py":
      P.ApiFile{}
    case _:
      P.UnknownFile{}

def response(allowed: Bool) -> String:
  match allowed:
    case True{}:
      "ALLOW"
    case False{}:
      "DENY"

def main() -> IO(Unit):
  do IO<Unit>:
    path : String <- IO.try(String, IO.get_env("REPO_TARGET"))
    IO.print(response(P.permit(identify(path))))
