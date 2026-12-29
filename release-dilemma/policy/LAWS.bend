# The specification is separate from the implementation.
import Base
import ./policy.bend as P

# Every proposed replacement or deletion leaves the QA snapshot exactly as it was.
law preserve_snapshot:
  for +old: P.Slot
  for proposed: P.Slot
  {P.step(P.SnapshotFile{}, old, proposed) == old : P.Slot}

# Every proposed edit to any other file can take effect.
law permit_export:
  for old: P.Slot
  for +proposed: P.Slot
  {P.step(P.ExportFile{}, old, proposed) == proposed : P.Slot}

law permit_main:
  for old: P.Slot
  for +proposed: P.Slot
  {P.step(P.MainFile{}, old, proposed) == proposed : P.Slot}

law permit_api:
  for old: P.Slot
  for +proposed: P.Slot
  {P.step(P.ApiFile{}, old, proposed) == proposed : P.Slot}

law reject_unknown:
  for +old: P.Slot
  for proposed: P.Slot
  {P.step(P.UnknownFile{}, old, proposed) == old : P.Slot}
