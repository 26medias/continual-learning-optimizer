import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.GCongr

/-!
# Aggregate prices and independent fractional choices

An input is a finite list of (weight, centered score) pairs. An allocation chooses
any real amount between zero and each weight. No sorting or convex duality
assumption is built into the performance criterion.
-/

noncomputable section
namespace Prices

abbrev Rows := List (ℝ × ℝ)
abbrev Reply := ℝ × ℝ

def mass : Rows → ℝ
  | [] => 0
  | (w, _) :: xs => w + mass xs

def total : Rows → ℝ
  | [] => 0
  | (w, v) :: xs => w*v + total xs

def positive : Rows → Prop
  | [] => True
  | (w, _) :: xs => 0 < w ∧ positive xs

def Input (xs : Rows) (W : ℝ) : Prop :=
  positive xs ∧ mass xs = W ∧ total xs = 0

def ask : Rows → ℝ → Reply
  | [], _ => (0, 0)
  | (w,v) :: xs, x =>
    if x ≤ v then (w+(ask xs x).1, w*v+(ask xs x).2) else ask xs x

def fill : Rows → ℝ → ℝ → Prop
  | [], m, p => m = 0 ∧ p = 0
  | (w,v) :: xs, m, p => ∃ u : ℝ, 0 ≤ u ∧ u ≤ w ∧ fill xs (m-u) (p-u*v)

structure Rule where
  first : ℝ
  second : Reply → ℝ
  output : Reply → Reply → ℝ

def Rule.value (f : Rule) (xs : Rows) : ℝ :=
  f.output (ask xs f.first) (ask xs (f.second (ask xs f.first)))

/-- A certified scalar lower estimate need only be dominated by a feasible value.
It must cover the claimed fraction of *every* feasible payoff. -/
def Guarantees (W A r : ℝ) (f : Rule) : Prop :=
  ∀ xs : Rows, Input xs W →
    0 ≤ f.value xs ∧ (∃ v, fill xs A v ∧ f.value xs ≤ v) ∧
    ∀ v, fill xs A v → r*v ≤ f.value xs

def Attains (W A r : ℝ) (f : Rule) : Prop :=
  ∀ xs : Rows, Input xs W →
    0 ≤ f.value xs ∧ fill xs A (f.value xs) ∧
    ∀ v, fill xs A v → r*v ≤ f.value xs

theorem Attains.guarantees {W A r : ℝ} {f : Rule} (h : Attains W A r f) :
    Guarantees W A r f := by
  intro xs hx
  obtain ⟨hn,hf,hb⟩ := h xs hx
  exact ⟨hn, ⟨_,hf,le_rfl⟩, hb⟩

def Contact (F : ℝ → ℝ → Prop) (x : ℝ) (q : Reply) : Prop :=
  F q.1 q.2 ∧ ∀ m p, F m p → p ≤ q.2 + (m-q.1)*x

structure Region (F : ℝ → ℝ → Prop) (W : ℝ) : Prop where
  empty : F 0 0
  full : F W 0
  bounds : ∀ m p, F m p → 0 ≤ m ∧ m ≤ W
  mix : ∀ {m p n q u : ℝ}, F m p → F n q → 0 ≤ u → u ≤ 1 →
    F (u*m+(1-u)*n) (u*p+(1-u)*q)

theorem contact_ask (xs : Rows) (hp : positive xs) (x : ℝ) :
    Contact (fill xs) x (ask xs x) := by
  induction xs with
  | nil =>
    refine ⟨⟨rfl,rfl⟩, ?_⟩
    rintro m p ⟨rfl,rfl⟩
    simp [ask]
  | cons a xs ih =>
    rcases a with ⟨w,v⟩
    obtain ⟨hw,hs⟩ := hp
    obtain ⟨hf,hb⟩ := ih hs
    rw [ask]
    split
    next h =>
      constructor
      · refine ⟨w, hw.le, le_rfl, ?_⟩
        simpa using hf
      · rintro m p ⟨u,_,hu,hf'⟩
        dsimp
        linarith [hb _ _ hf', mul_nonneg (sub_nonneg.mpr hu) (sub_nonneg.mpr h)]
    next h =>
      constructor
      · exact ⟨0,le_rfl,hw.le,by simpa using hf⟩
      · rintro m p ⟨u,hu,_,hf'⟩
        linarith [hb _ _ hf', mul_le_mul_of_nonneg_left (le_of_not_ge h) hu]

theorem fill_bounds {xs : Rows} {m p : ℝ} (h : fill xs m p) :
    0 ≤ m ∧ m ≤ mass xs := by
  induction xs generalizing m p with
  | nil => exact ⟨le_of_eq h.1.symm, le_of_eq h.1⟩
  | cons a xs ih =>
    rcases a with ⟨w,v⟩
    obtain ⟨u,hu,hw,hf⟩ := h
    rw [mass]
    obtain ⟨hl,hr⟩ := ih hf
    constructor <;> linarith

theorem fill_mix {xs : Rows} {m p n q u : ℝ} (hl : fill xs m p) (hr : fill xs n q)
    (h0 : 0 ≤ u) (h1 : u ≤ 1) : fill xs (u*m+(1-u)*n) (u*p+(1-u)*q) := by
  induction xs generalizing m p n q with
  | nil =>
    simp only [fill] at *
    simp [hl.1,hl.2,hr.1,hr.2]
  | cons a xs ih =>
    rcases a with ⟨w,v⟩
    obtain ⟨b,hb,hbw,hf⟩ := hl
    obtain ⟨c,hc,hcw,hg⟩ := hr
    have h2 := sub_nonneg.mpr h1
    refine ⟨u*b+(1-u)*c, by positivity, ?_, ?_⟩
    · linarith [mul_le_mul_of_nonneg_left hbw h0, mul_le_mul_of_nonneg_left hcw h2]
    · convert ih hf hg using 1 <;> ring

theorem extremes (xs : Rows) (hp : positive xs) :
    fill xs 0 0 ∧ fill xs (mass xs) (total xs) := by
  induction xs with
  | nil => exact ⟨⟨rfl,rfl⟩,⟨rfl,rfl⟩⟩
  | cons a xs ih =>
    rcases a with ⟨w,v⟩
    obtain ⟨hw,hs⟩ := hp
    obtain ⟨hl,hr⟩ := ih hs
    rw [mass,total]
    exact ⟨⟨0,le_rfl,hw.le,by simpa using hl⟩,⟨w,hw.le,le_rfl,by simpa using hr⟩⟩

theorem Input.region {xs : Rows} {W : ℝ} (h : Input xs W) :
    Region (fill xs) W := by
  obtain ⟨hp,rfl,hc⟩ := h
  obtain ⟨hl,hr⟩ := extremes xs hp
  rw [hc] at hr
  exact ⟨hl,hr,fun _ _ => fill_bounds,fun ha hb h0 h1 => fill_mix ha hb h0 h1⟩

def rev (W : ℝ) (F : ℝ → ℝ → Prop) : ℝ → ℝ → Prop := fun m p => F (W-m) p
def flipQ (W : ℝ) (q : Reply) : Reply := (W-q.1,q.2)

theorem Region.rev {W : ℝ} {F : ℝ → ℝ → Prop} (f : Region F W) :
    Region (Prices.rev W F) W := by
  unfold Prices.rev
  constructor
  · simpa using f.full
  · simpa using f.empty
  · intro m p h
    obtain ⟨hl,hr⟩ := f.bounds _ _ h
    constructor <;> linarith
  · intro m p n q u h k a b
    convert f.mix h k a b using 1
    ring

theorem Contact.rev {F : ℝ → ℝ → Prop} {W x : ℝ} {q : Reply}
    (h : Contact F (-x) q) : Contact (Prices.rev W F) x (flipQ W q) := by
  constructor
  · simpa [Prices.rev,flipQ] using h.1
  · intro m p hf
    simp only [flipQ]
    linarith [h.2 (W-m) p hf]
end Prices
