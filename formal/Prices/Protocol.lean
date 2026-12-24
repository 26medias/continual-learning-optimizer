import Prices.Model
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.LinearCombination

/-! The batch protocol and the exact scalar success criterion. -/

noncomputable section
namespace Prices.Batch

structure Sample (W : ℝ) where
  rows : Rows
  value : ℝ
  valid : Input rows W
  feasible : fill rows 1 value
  optimal : ∀ p : ℝ, fill rows 1 p → p ≤ value

inductive Plan : List ℕ → Type
  | stop (output : ℝ) : Plan []
  | step {b : ℕ} {bs : List ℕ} (prices : Fin b → ℝ)
      (next : (Fin b → Reply) → Plan bs) : Plan (b :: bs)

def Plan.eval {bs : List ℕ} (p : Plan bs) (xs : Rows) : ℝ :=
  match p with
  | .stop z => z
  | .step xs' k => (k (fun i => ask xs (xs' i))).eval xs

variable {W ε : ℝ} {bs : List ℕ}

def Good (ε : ℝ) (p : Plan bs) (s : Sample W) : Prop :=
  (1-ε)*s.value ≤ p.eval s.rows ∧ p.eval s.rows ≤ s.value

open Classical in
def hit (ε : ℝ) (p : Plan bs) (s : Sample W) : ℝ := if Good ε p s then 1 else 0

def score (ε : ℝ) (p : Plan bs) (xs : List (Sample W)) : ℝ :=
  (xs.map (hit ε p)).sum

theorem score_append (p : Plan bs) (xs ys : List (Sample W)) :
    score ε p (xs ++ ys) = score ε p xs + score ε p ys := by simp [score]

theorem score_le (p : Plan bs) (xs : List (Sample W)) :
    score ε p xs ≤ xs.length := by
  induction xs with
  | nil => simp [score]
  | cons x xs ih =>
    simp only [score, List.map_cons, List.sum_cons,List.length_cons,Nat.cast_add,Nat.cast_one] at *
    have h : hit ε p x ≤ 1 := by unfold hit; split <;> norm_num
    linarith

theorem score_zero (p : Plan bs) (xs : List (Sample W))
    (h : ∀ x ∈ xs, ¬ Good ε p x) : score ε p xs = 0 := by
  induction xs with
  | nil => simp [score]
  | cons x xs ih =>
    simp only [List.forall_mem_cons] at h
    change hit ε p x + score ε p xs = 0
    rw [ih h.2, hit, if_neg h.1,add_zero]

def capacity : List ℕ → ℕ
  | [] => 1
  | b::bs => (b+1)*capacity bs

/-- Price counts need not be uniform. k can be any nonnegative integer
with b ≤ 2^k in every round. -/
def Budget (k : ℕ) (bs : List ℕ) := ∀ b ∈ bs, b ≤ 2^k

end Prices.Batch
