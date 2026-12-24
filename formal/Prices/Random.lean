import Prices.Scale
import Prices.Blocks
import Mathlib.MeasureTheory.Integral.Bochner.Basic

/-! The finite form of both randomized lower bounds. The only measurability
condition is integrability of each input's success indicator. -/

noncomputable section
open MeasureTheory Finset
namespace Prices.Batch

variable {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {W ε : ℝ} {bs : List ℕ} {k : ℕ} {f : Ω → Plan bs}

def Reliable (W ε : ℝ) (μ : Measure Ω) (f : Ω → Plan bs) :=
  ∀ t : Sample W, Integrable (fun ω => hit ε (f ω) t) μ ∧
    2/3 ≤ ∫ ω, hit ε (f ω) t ∂μ

theorem expected (h : Reliable W ε μ f) (xs : List (Sample W)) :
    Integrable (fun ω => score ε (f ω) xs) μ ∧
    2/3*(xs.length:ℝ) ≤ ∫ ω, score ε (f ω) xs ∂μ := by
  induction xs with
  | nil => simp [score]
  | cons t xs ih =>
    have he (ω : Ω) : score ε (f ω) (t::xs) = hit ε (f ω) t + score ε (f ω) xs := rfl
    simp only [he,List.length_cons,Nat.cast_succ]
    rw [integral_add (h t).1 ih.1]
    exact ⟨(h t).1.add ih.1,by linarith [ih.2,(h t).2]⟩

theorem randomScale (he : ε ≤ 1/4) (h : Reliable W ε μ f) (N : ℕ) (hN : 2*7^N ≤ W) :
    N+1 ≤ 3*capacity bs := by
  classical
  let xs := (univ : Finset (Fin (N+1))).toList.map (Scale.instanceAt hN)
  have len : xs.length = N+1 := by simp [xs]
  obtain ⟨hint,hlo⟩ := expected h xs
  have upper (ω : Ω) : score ε (f ω) xs ≤ 2*(capacity bs:ℝ) := by
    let S := univ.filter fun i => Good ε (f ω) (Scale.instanceAt hN i)
    have bound := Scale.count hN he (f ω) S fun i hi => (mem_filter.mp hi).2
    have hb : S.card ≤ 2*capacity bs := by omega
    have heq : score ε (f ω) xs = (S.card:ℝ) := by
      simp [xs,S,score,Function.comp_def,hit,Finset.sum_boole]
    rw [heq]
    exact_mod_cast hb
  have hu := integral_mono hint (integrable_const (2*(capacity bs:ℝ))) upper
  simp only [len,Nat.cast_succ] at hlo
  simp at hu
  have hi : (N:ℝ)+1 ≤ 3*capacity bs := by linarith
  exact_mod_cast hi

theorem randomPrecision (hw : 2 ≤ W) (he : 0 ≤ ε) (h : Reliable W ε μ f)
    (hb : Budget k bs) (n : ℕ) (hn : ε*48^n < 1/2) :
    n ≤ 3*bs.length*(k+2) := by
  obtain ⟨xs,hx⟩ := nested W hw he hn
  obtain ⟨hint,hlo⟩ := expected h xs
  have hp : (0:ℝ) < xs.length := by rw [hx.size]; positivity
  have hu := integral_mono
    (((hint.const_mul 2).sub (integrable_const (xs.length:ℝ))).const_mul (n:ℝ))
    (integrable_const ((bs.length:ℝ)*(k+2)*xs.length)) (fun ω => hx.count (f ω) hb)
  change (∫ ω, (n:ℝ)*(2*score ε (f ω) xs-xs.length) ∂μ) ≤ _ at hu
  rw [integral_const_mul,integral_sub (hint.const_mul 2) (integrable_const _),
    integral_const_mul] at hu
  simp at hu
  have hi : (n:ℝ) ≤ 3*bs.length*(k+2:ℝ) := by
    apply le_of_mul_le_mul_right _ hp
    linarith only [hu, mul_le_mul_of_nonneg_left hlo (Nat.cast_nonneg n)]
  exact_mod_cast hi

theorem randomLower (hw : 2 ≤ W) (h0 : 0 ≤ ε) (he : ε ≤ 1/4)
    (h : Reliable W ε μ f) (hb : Budget k bs) :
    (∀ N : ℕ, 2*7^N ≤ W → N+1 ≤ 3*capacity bs) ∧
    (∀ n : ℕ, ε*48^n < 1/2 → n ≤ 3*bs.length*(k+2)) :=
  ⟨randomScale he h,randomPrecision hw h0 h hb⟩

end Prices.Batch
