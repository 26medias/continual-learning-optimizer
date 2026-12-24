import Prices.Lower
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Topology.Instances.Real.Lemmas

noncomputable section
namespace Prices

/-- A single explicit rule works for both orientations of every admissible
quota. Even a scalar lower estimate cannot do better on the unit quota,
including when told the exact number of rows in advance for any n ≥ 4. -/
def Optimal (α t r : ℝ) : Prop :=
  (∀ W A : ℝ, 0 < W → α*W ≤ A → α*W ≤ W-A → Attains W A r (two W A t)) ∧
  (∀ C : ℝ, r < C → ∀ n : ℕ, 4 ≤ n → ∀ f : Rule, ¬ WithCount (1/α) 1 C f n)

theorem Optimal.unrestricted (h : Optimal α t r) (hc : r < C) (f : Rule) :
    ¬ Guarantees (1/α) 1 C f := fun g => h.2 C hc 4 le_rfl f (g.withCount 4)

variable {α t r : ℝ}

theorem Design.optimal (d : Design α t r) (ha : α*(1+t) < 2*t)
    (active : r*t = α ∨ r = 1-(1-α)*t) : Optimal α t r :=
  ⟨fun _ _ => d.achieved, fun _ hc _ hn f h => d.four ha active hc f
    (h.shorten (one_div_pos.mpr d.pos) hn)⟩

private theorem lightAux {s : ℝ} (hs : 0 < s) (hs' : s ≤ 1/2) :
    Optimal (s^2) (s/(2-s)) (2*s-s^2) := by
  have hd : 0 < 2-s := by linarith
  have he : (2*s-s^2)*(s/(2-s)) = s^2 := by field_simp; ring
  apply Design.optimal _ _ (Or.inl he)
  · constructor
    · positivity
    · nlinarith
    · positivity
    · exact (div_lt_one hd).mpr (by linarith)
    · nlinarith
    · nlinarith [sq_nonneg (1-s)]
    · field_simp
      ring
    · exact he.le
    · field_simp
      rw [le_div_iff₀ hd]
      nlinarith [mul_nonneg (show 0 ≤ 1-s by linarith) (show 0 ≤ 1-2*s by linarith)]
  · field_simp
    rw [div_lt_div_iff_of_pos_right hd]
    nlinarith

/-- The first branch of the exact two-price formula in Theorem 2. -/
theorem twoPricesSmall (ha : 0 < α) (hb : α ≤ 1/4) :
    Optimal α (Real.sqrt α/(2-Real.sqrt α)) (2*Real.sqrt α-α) := by
  have hs := Real.sqrt_pos.mpr ha
  have he := Real.sq_sqrt ha.le
  have ans := lightAux hs (by nlinarith)
  rwa [he] at ans


def Root (α t : ℝ) : Prop := 0 < t ∧ t < 1 ∧ (1-t)^2 = (1-α)*t*(1+t)^2

private theorem rootExists (ha : 1/4 ≤ α) (hb : α ≤ 1/2) :
    ∃ t, 1/3 ≤ t ∧ t < 1/2 ∧ Root α t := by
  let p : ℝ → ℝ := fun u => (1-u)^2 - (1-α)*u*(1+u)^2
  have hp : Continuous p :=
    ((continuous_const.sub continuous_id).pow 2).sub
      ((continuous_const.mul continuous_id).mul ((continuous_const.add continuous_id).pow 2))
  have hl : 0 ≤ p (1/3) := by unfold p; linarith
  have hr : p (1/2) < 0 := by unfold p; linarith
  obtain ⟨t,⟨ht,hu⟩,he⟩ := intermediate_value_Icc' (by norm_num : (1:ℝ)/3 ≤ 1/2)
    hp.continuousOn (show (0:ℝ) ∈ Set.Icc (p (1/2)) (p (1/3)) from ⟨hr.le,hl⟩)
  have hu' := hu.lt_of_ne (by rintro rfl; linarith)
  exact ⟨t,ht,hu',by linarith,by linarith,sub_eq_zero.mp he⟩

private theorem rootOrder {u : ℝ} (hb : α ≤ 1/2) (h : Root α t) (k : Root α u) :
    t ≤ u := by
  obtain ⟨ht,ht1,he⟩ := h
  obtain ⟨hu,hu1,hf⟩ := k
  by_contra! h'
  have hp : 0 < 1-α := by linarith
  have h1 : (1-t)^2 < (1-u)^2 := by gcongr; linarith
  have h2 : (1-α)*u*(1+u)^2 ≤ (1-α)*t*(1+t)^2 := by gcongr
  linarith

/-- The second branch, including existence and uniqueness of the cubic
root in (0,1). Both branches apply at the transition point. -/
theorem twoPricesLarge (ha : 1/4 ≤ α) (hb : α ≤ 1/2) :
    ∃ t, Root α t ∧ (∀ u, Root α u → u = t) ∧ Optimal α t (4*t/(1+t)^2) := by
  obtain ⟨t,ht,_,hroot⟩ := rootExists ha hb
  refine ⟨t,hroot,fun u h => le_antisymm (rootOrder hb h hroot) (rootOrder hb hroot h),?_⟩
  obtain ⟨hp,hu,he⟩ := hroot
  have hα : 0 < α := by linarith
  have hα' : 0 < 1-α := by linarith
  have hsq : (1-(1-α)*t)*(1+t)^2 = 4*t := by linarith
  have hlight : (1-(1-α)*t)*t ≤ α := by
    have aux : 0 ≤ α-(1-α)*t := by
      apply nonneg_of_mul_nonneg_left _ (show 0 < t*(1+t) by positivity)
      linarith
    linarith [mul_nonneg (sub_nonneg.mpr hu.le) aux]
  have hs : α*(1+t) < 2*t := by
    rcases hb.eq_or_lt with h|h
    · have h' : 1/3 < t := ht.lt_of_ne (by
        intro e
        rw [← e,h] at he
        norm_num at he)
      rw [h]
      linarith
    · linarith [mul_lt_mul_of_pos_right h (show 0 < 1+t by positivity)]
  rw [(div_eq_iff (show (1+t)^2 ≠ 0 by positivity)).mpr hsq.symm]
  apply Design.optimal _ hs (Or.inr rfl)
  exact ⟨hα,hb,hp,hu,by nlinarith,by nlinarith,hsq,hlight,le_rfl⟩

/-- For a one-percent quota the optimal guarantee is exactly nineteen
percent, attained with normalized second price one nineteenth. -/
theorem onePercent : Optimal (1/100) (1/19) (19/100) := by
  apply Design.optimal
  · constructor <;> norm_num
  · norm_num
  · left; norm_num

end Prices
