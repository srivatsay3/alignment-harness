import Model.Safety
import Rel.Safety

/-!
# A form of `resolve` that the kernel can evaluate

An AI agent wrote this file. Only `Rel/Examples.lean` uses it. `walk` in `Model/World.lean` has a recursion on a
pair, and the kernel cannot evaluate that recursion on a concrete world. `walkS` has two structural
recursions, and `resolve_eq` says that the two forms give the same answer.
-/

namespace Rel

open Model

/-- The walk up to the next link. `jump` is what comes after the link. -/
def walkTo (jump : Place → Path → Path → Answer) (stay : Bool) (world : World) : Path → Step → Answer
  | _, .stop r => r
  | [], .go here => .reach here (.is .folder)
  | _ :: t, .go here => walkTo jump stay world t (step world t stay here)
  | [], .jump _ _ => .stuck
  | _ :: t, .jump here target => jump here target t

def walkS (stay : Bool) (world : World) : Nat → Path → Step → Answer
  | 0 => walkTo (fun _ _ _ => .stuck) stay world
  | f + 1 => walkTo (fun here target t => walkS stay world f (target ++ t) (step world (target ++ t) stay here)) stay world

theorem walk_eq (fuel : Nat) (todo : Path) (now : Step) (stay : Bool) (world : World) :
    walk fuel todo now stay world = walkS stay world fuel todo now := by
  fun_induction walk fuel todo now stay world with
  | case1 fuel todo r => cases fuel <;> cases todo <;> rfl
  | case2 fuel => cases fuel <;> rfl
  | case3 fuel _ _ _ ih => rw [ih]; cases fuel <;> rfl
  | case4 fuel => cases fuel <;> rfl
  | case5 => rfl
  | case6 _ _ _ _ _ ih => rw [ih]; rfl

def resolveS (world : World) (path : Path) (stay : Bool) : Answer :=
  walkS stay world hops path (step world path stay [])

theorem resolve_eq : resolve = resolveS := by
  funext world path stay
  exact walk_eq ..

end Rel
