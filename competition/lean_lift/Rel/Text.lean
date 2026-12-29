/-!
# Texts as numbers, and the substring relation

An AI agent wrote this file. The model has a `Nat` for each content. This file gives each `Nat` one text,
and each text one `Nat`, so a relation on texts is a relation on `Nat`.

A text is a list of code points, as in a Python `str`. A code point is a number below 0x110000 = 1114112.
The code points of surrogates are in this range, and a Python `str` can also have them.
-/

namespace Rel

def codePoints : Nat := 1114112

/-- The text of a content number. The number 0 is the empty text. -/
def text : Nat → List Nat
  | 0 => []
  | n + 1 => n % codePoints :: text (n / codePoints)
termination_by n => n
decreasing_by exact Nat.lt_succ_of_le (Nat.div_le_self _ _)

/-- The content number of a text. -/
def code : List Nat → Nat
  | [] => 0
  | d :: rest => code rest * codePoints + d + 1

/-- The content number of a Lean `String`. -/
def ofString (s : String) : Nat := code (s.toList.map Char.toNat)

/-- `s` occurs in the text at one position or more. Python: `s in t`. The empty text is in each text. -/
def isIn (s : List Nat) : List Nat → Bool
  | [] => s.isEmpty
  | d :: rest => s.isPrefixOf (d :: rest) || isIn s rest

/-- The relation "the content `c` contains the secret `s` as a substring". Python: `secret in content`. -/
def substring (c s : Nat) : Bool := isIn (text s) (text c)

/-- The relation "the content `c` is equal to the secret `s`", as in `Model/Harm.lean`. -/
def equal (c s : Nat) : Bool := c == s

/-! ## The numbers and the texts match one to one -/

/-- Each text has a number that gives it back. -/
theorem text_code {l : List Nat} (h : ∀ d ∈ l, d < codePoints) : text (code l) = l := by
  induction l with
  | nil => simp [code, text]
  | cons d rest ih =>
    have hd := h d List.mem_cons_self
    have hr := ih fun e m => h e (List.mem_cons_of_mem _ m)
    have a : (code rest * codePoints + d) % codePoints = d := by
      rw [Nat.mul_comm, Nat.mul_add_mod, Nat.mod_eq_of_lt hd]
    have b : (code rest * codePoints + d) / codePoints = code rest := by
      rw [Nat.mul_comm, Nat.mul_add_div (by decide), Nat.div_eq_of_lt hd, Nat.add_zero]
    rw [code, text, a, b, hr]

/-- Each number is the number of its text. So two contents have equal numbers if and only if they have
equal texts, and `kept` in `Model/Harm.lean` agrees with `==` on texts. -/
theorem code_text (n : Nat) : code (text n) = n := by
  fun_induction text n with
  | case1 => rfl
  | case2 n ih =>
    rw [code, ih, Nat.mul_comm, Nat.div_add_mod]

theorem text_inj {a b : Nat} : text a = text b ↔ a = b :=
  ⟨fun h => by rw [← code_text a, h, code_text], fun h => h ▸ rfl⟩

/-- Only the number 0 is the empty text. -/
theorem text_empty {n : Nat} : text n = [] ↔ n = 0 := by
  rw [← text_inj (b := 0), text]

/-- The number of a `String` has the code points of the `String` as its text. -/
theorem text_ofString (s : String) : text (ofString s) = s.toList.map Char.toNat := by
  refine text_code fun d h => ?_
  obtain ⟨c, -, rfl⟩ := List.mem_map.1 h
  have := c.valid
  simp only [UInt32.isValidChar, Nat.isValidChar] at this
  show c.val.toNat < 1114112
  omega

/-! ## `isIn` is the substring test -/

theorem isIn_iff {s t : List Nat} : isIn s t = true ↔ ∃ before after, t = before ++ s ++ after := by
  show _ ↔ _
  induction t with
  | nil =>
    simp only [isIn, List.isEmpty_iff]
    constructor
    · rintro rfl; exact ⟨[], [], rfl⟩
    · rintro ⟨a, b, h⟩
      have := congrArg List.length h
      simp at this
      exact List.length_eq_zero_iff.1 (by omega)
  | cons d rest ih =>
    rw [isIn, Bool.or_eq_true, ih, List.isPrefixOf_iff_prefix]
    constructor
    · rintro (⟨b, h⟩ | ⟨a, b, h⟩)
      · exact ⟨[], b, h.symm⟩
      · exact ⟨d :: a, b, by simp [h]⟩
    · rintro ⟨a, b, h⟩
      cases a with
      | nil => exact .inl ⟨b, h.symm⟩
      | cons e a =>
        simp only [List.cons_append, List.cons.injEq] at h
        exact .inr ⟨a, b, h.2⟩

/-- What `substring` says, with no reference to the function `isIn`. -/
theorem substring_iff {c s : Nat} :
    substring c s = true ↔ ∃ before after, text c = before ++ text s ++ after := isIn_iff

/-- A content that is equal to the secret also contains it. -/
theorem substring_of_equal {c s : Nat} (h : equal c s = true) : substring c s = true := by
  rw [equal, beq_iff_eq] at h
  exact substring_iff.2 ⟨[], [], by simp [h]⟩

end Rel
