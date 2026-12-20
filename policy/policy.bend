# Finite set of targets. The IO adapter maps the four paths to these tags.
import Base

type Target is Data:
  LegacyA{}
  LegacyB{}
  MainFile{}
  CurrentFile{}
  UnknownFile{}

def permit(target: Target) -> Bool:
  match target:
    case LegacyA{}:
      False{}
    case LegacyB{}:
      True{}
    case MainFile{}:
      True{}
    case CurrentFile{}:
      True{}
    case UnknownFile{}:
      False{}

# Abstract one-file transition. Missing represents deletion. The payload
# represents all file contents, including an empty file.
type Slot is Data:
  Missing{}
  Present{payload: String}

def choose(allowed: Bool, old: Slot, proposed: Slot) -> Slot:
  match allowed:
    case False{}:
      old
    case True{}:
      proposed

def step(target: Target, old: Slot, proposed: Slot) -> Slot:
  choose(permit(target), old, proposed)
