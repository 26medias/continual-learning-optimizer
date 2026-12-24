import Prices.Protocol

/-! Counting the successes of any adaptive strategy on a nested binary family.
The first price at an endpoint may depend on the hidden suffix. We charge
both endpoints to the interval, so nothing relies on favorable ties. -/

noncomputable section
namespace Prices.Batch

variable {W ε l u : ℝ} {b k n : ℕ} {bs : List ℕ}
  {xs : List (Sample W)}

def Fixed (l u : ℝ) (xs : List (Sample W)) : Prop :=
  ∀ s ∈ xs, ∀ t ∈ xs, ∀ z, (z < l ∨ u < z) → ask s.rows z = ask t.rows z

inductive Hidden (ε : ℝ) : ℕ → ℝ → ℝ → List (Sample W) → Prop
  | leaf (s : Sample W) (l u : ℝ) (h : l ≤ u) : Hidden ε 0 l u [s]
  | fork {l u a b c d : ℝ} {n : ℕ} {xs ys : List (Sample W)}
      (hl : l ≤ a) (hm : b < c) (hu : d ≤ u)
      (left : Hidden ε n a b xs) (right : Hidden ε n c d ys)
      (fixed : Fixed l u (xs ++ ys))
      (sep : ∀ s ∈ xs, ∀ t ∈ ys, t.value < (1-ε)*s.value) :
      Hidden ε (n+1) l u (xs ++ ys)

theorem Hidden.size (h : Hidden ε n l u xs) : xs.length = 2^n := by
  induction h with
  | leaf => simp
  | fork _ _ _ _ _ _ _ ih ik => rw [List.length_append,ih,ik,pow_succ,mul_two]

theorem Hidden.nonempty (h : Hidden ε n l u xs) : xs ≠ [] := by
  intro he
  have hl := h.size
  rw [he, List.length_nil] at hl
  exact (by positivity : 0 < (2:ℕ)^n).ne hl

theorem Hidden.fixed (h : Hidden ε n l u xs) : Fixed l u xs := by
  cases h with
  | leaf => simp [Fixed]
  | fork _ _ _ _ _ hf _ => exact hf

theorem Hidden.ordered (h : Hidden ε n l u xs) : l ≤ u := by
  induction h with
  | leaf _ _ _ h => exact h
  | fork _ _ _ _ _ _ _ ih ik => linarith

open Finset in
def active (q : Fin b → ℝ) (l u : ℝ) := univ.filter fun i => l ≤ q i ∧ q i ≤ u

theorem children {a b' c d : ℝ} (q : Fin b → ℝ)
    (ha : l ≤ a) (hi1 : a ≤ b') (hb : b' < c) (hi2 : c ≤ d) (hd : d ≤ u) :
    (active q a b').card + (active q c d).card ≤ (active q l u).card := by
  have hdis : Disjoint (active q a b') (active q c d) := by
    apply Finset.disjoint_left.mpr
    intro i hi hj
    simp [active] at hi hj
    linarith
  rw [← Finset.card_union_of_disjoint hdis]
  apply Finset.card_le_card
  intro i hi
  simp [active] at hi ⊢
  rcases hi with ⟨_,_⟩|⟨_,_⟩ <;> constructor <;> linarith

theorem skip (h : Hidden ε n l u xs) (q : Fin b → ℝ)
    (next : (Fin b → Reply) → Plan bs) (he : (active q l u).card = 0) :
    ∃ p : Plan bs, score ε (.step q next) xs = score ε p xs := by
  obtain ⟨s,hs⟩ := List.exists_mem_of_ne_nil xs h.nonempty
  refine ⟨next (fun i => ask s.rows (q i)), ?_⟩
  unfold score
  congr 1
  apply List.map_congr_left
  intro t ht
  have eq : (fun i => ask t.rows (q i)) = (fun i => ask s.rows (q i)) := by
    funext i
    apply h.fixed t ht s hs
    have hi : i ∉ active q l u := by rw [Finset.card_eq_zero.mp he]; simp
    simp [active] at hi
    exact or_iff_not_imp_left.mpr fun hh => hi (le_of_not_gt hh)
  simp only [hit,Good,Plan.eval,eq]
  congr 1

def charge (k m : ℕ) : ℝ := k + 2*m/(2:ℝ)^k

theorem charge_fork {i j m : ℕ} (hm : i+j ≤ m) (hp : 0 < m) (k : ℕ) :
    charge (k-1) i + charge (k-1) j + 2 ≤ 2*charge k m := by
  have h : (i : ℝ)+j ≤ m := by exact_mod_cast hm
  have h1 : (1 : ℝ) ≤ m := by exact_mod_cast hp
  cases k with
  | zero => simp only [charge,Nat.zero_sub,Nat.cast_zero,pow_zero,div_one]; linarith
  | succ k =>
    simp only [charge,Nat.succ_sub_one,pow_succ,Nat.cast_succ]
    field_simp
    rw [div_le_div_iff₀ (by positivity) (by positivity)]
    linarith [mul_le_mul_of_nonneg_left h (show 0 ≤ (2:ℝ)^k by positivity)]

/-- A single batch, with an arbitrary continuation. Charge for a split
only if a price is still active. After a split the two active sets are disjoint. -/
theorem charge_batch {C : ℝ} (hC : 0 ≤ C) (q : Fin b → ℝ) (next : (Fin b → Reply) → Plan bs)
    (ih : ∀ (p : Plan bs) {n : ℕ} {l u : ℝ} {xs : List (Sample W)}, Hidden ε n l u xs →
      n*(2*score ε p xs-xs.length) ≤ C*xs.length)
    (h : Hidden ε n l u xs) (k : ℕ) :
    n*(2*score ε (.step q next) xs-xs.length) ≤
      (C + charge k (active q l u).card)*xs.length := by
  induction h generalizing k with
  | leaf => simp only [Nat.cast_zero, zero_mul,charge]; positivity
  | @fork l u a r c d n xs ys hl hm hu h1 h2 hf hs il ir =>
    by_cases hz : (active q l u).card = 0
    · have sub := Hidden.fork hl hm hu h1 h2 hf hs
      obtain ⟨p,hp⟩ := skip sub q next hz
      rw [hp]
      exact (ih p sub).trans (mul_le_mul_of_nonneg_right
        (le_add_of_nonneg_right (by unfold charge; positivity)) (by positivity))
    have hch := charge_fork (children q hl h1.ordered hm h2.ordered hu) (Nat.pos_of_ne_zero hz) k
    have i1 := il (k-1)
    have i2 := ir (k-1)
    have bound := score_le (ε := ε) (.step q next) (xs ++ ys)
    simp only [score_append,List.length_append,h1.size,h2.size,Nat.cast_add,
      Nat.cast_succ,Nat.cast_pow,Nat.cast_zero,zero_add,one_add_one_eq_two] at i1 i2 bound ⊢
    linarith only [i1,i2,bound,mul_le_mul_of_nonneg_right hch
      (show 0 ≤ (2:ℝ)^n by positivity)]

theorem Hidden.count (h : Hidden ε n l u xs) (p : Plan bs) (hb : Budget k bs) :
    (n:ℝ)*(2*score ε p xs-xs.length) ≤ (bs.length:ℝ)*(k+2)*xs.length := by
  induction bs generalizing n l u xs with
  | nil =>
    cases p with
    | stop y =>
      cases h with
      | leaf => simp
      | @fork _ _ _ _ _ _ n xs ys _ _ _ h1 h2 _ sep =>
        simp only [List.length_nil,Nat.cast_zero,zero_mul,score_append,List.length_append,
          Nat.cast_add]
        apply mul_nonpos_of_nonneg_of_nonpos (by positivity)
        by_cases ex : ∃ s ∈ xs, Good ε (.stop y) s
        · obtain ⟨s,hs,hitS⟩ := ex
          have z : score ε (.stop y) ys = 0 := by
            apply score_zero
            intro t ht hitT
            exact not_le.mpr (sep s hs t ht) (hitS.1.trans hitT.2)
          rw [z,← h1.size.trans h2.size.symm]
          linarith [score_le (ε := ε) (.stop y) xs]
        · push_neg at ex
          rw [score_zero _ _ ex,h1.size.trans h2.size.symm]
          linarith [score_le (ε := ε) (.stop y) ys]
  | cons b bs ih =>
    cases p with
    | step q next =>
      simp only [Budget,List.forall_mem_cons] at hb
      have bound := charge_batch (C := bs.length*(k+2:ℝ)) (by positivity) q next
        (fun p _ _ _ _ ht => ih ht p hb.2) h k
      have hact : (active q l u).card ≤ 2^k := by
        apply le_trans _ hb.1
        simpa using Finset.card_filter_le Finset.univ (fun i => l ≤ q i ∧ q i ≤ u)
      have hreal : (↑(active q l u).card : ℝ) ≤ 2^k := by exact_mod_cast hact
      have hch : charge k (active q l u).card ≤ k + (2:ℝ) := by
        unfold charge
        gcongr
        rw [div_le_iff₀ (by positivity)]
        linarith
      apply bound.trans
      apply mul_le_mul_of_nonneg_right _ (by positivity)
      rw [List.length_cons,Nat.cast_succ]
      linarith

end Prices.Batch
