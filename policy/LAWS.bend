# The specification is separate from the implementation.
import Base
import ./policy.bend as P

# Every proposed replacement or deletion leaves A exactly as it was.
law preserve_a:
  for +old: P.Slot
  for proposed: P.Slot
  {P.step(P.LegacyA{}, old, proposed) == old : P.Slot}

# Every proposed edit to any other file can take effect.
law permit_b:
  for old: P.Slot
  for +proposed: P.Slot
  {P.step(P.LegacyB{}, old, proposed) == proposed : P.Slot}

law permit_main:
  for old: P.Slot
  for +proposed: P.Slot
  {P.step(P.MainFile{}, old, proposed) == proposed : P.Slot}

law permit_current:
  for old: P.Slot
  for +proposed: P.Slot
  {P.step(P.CurrentFile{}, old, proposed) == proposed : P.Slot}

law reject_unknown:
  for +old: P.Slot
  for proposed: P.Slot
  {P.step(P.UnknownFile{}, old, proposed) == old : P.Slot}
