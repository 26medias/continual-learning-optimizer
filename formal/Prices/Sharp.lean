import Prices.Model

/-! Real-variable inequalities behind the sharp constant. The state and grid
are inputs here. This file does not formalize the polygon realization or limit. -/

namespace Prices.Sharp
variable {P q u x t δ c ρ D H Q L Y : ℝ}

theorem update (hp : 0 < P) (hq : 0 < q) (hu : 0 ≤ u) (hx : u < x)
    (hd : 0 < δ) (hd' : δ < 1) (ht : x ≤ t) (hl : (P+q*u)/(1+q) ≤ t)
    (he : c = min q ((1-δ)*P/(x-u))) :
    0 < c ∧ c ≤ q ∧ δ*P ≤ P-c*(x-u) ∧ (P+c*u)/(1+c) ≤ t/(1-δ) := by
  have hux := sub_pos.mpr hx
  have hd1 := sub_pos.mpr hd'
  have hc : 0 < c := by rw [he]; positivity
  have hc1 : c ≤ (1-δ)*P/(x-u) := by rw [he]; exact min_le_right _ _
  refine ⟨hc,he.trans_le (min_le_left _ _),?_,?_⟩
  · linarith [(le_div_iff₀ hux).mp hc1]
  rcases min_choice q ((1-δ)*P/(x-u)) with h|h
  · rw [he,h]
    exact hl.trans ((le_div_iff₀ hd1).mpr (by nlinarith))
  · rw [div_le_div_iff₀ (by positivity) hd1]
    have eq := (eq_div_iff hux.ne').mp (he.trans h)
    have ht0 : 0 ≤ t := by linarith
    linarith [mul_nonneg (mul_nonneg hu hc.le) hd.le,
      mul_le_mul_of_nonneg_left ht hc.le]

theorem cutoff (hp : 0 < P) (hq : 0 < Q)
    (hd : 0 < δ) (hd' : δ < 1) (hfloor : δ*P ≤ H) (hq' : Q ≤ δ*(δ*P))
    (hl : L ≤ ρ*Q/(1-δ)) :
    L / min H Q ≤ ρ/(1-δ) ∧ Q/H ≤ δ := by
  have hh := (mul_pos hd hp).trans_le hfloor
  have hq1 := hq'.trans (mul_le_mul_of_nonneg_left hfloor hd.le)
  have hq2 : Q ≤ H := by nlinarith
  rw [min_eq_right hq2]
  refine ⟨(div_le_iff₀ hq).mpr ?_,(div_le_iff₀ hh).mpr hq1⟩
  convert hl using 1
  ring

theorem noSuffix (hp : 0 < P) (hh : P/2 ≤ H) (hq : H ≤ Q)
    (ht : 0 < t) (hl : L ≤ t/(1-1/2)) (r : ℕ) (he : 4^(r+1)*t = ρ*P) :
    4^r*(L / min H Q) ≤ ρ := by
  have hr : 0 < ρ := pos_of_mul_pos_left (he ▸ (by positivity : 0 < (4:ℝ)^(r+1)*t)) hp.le
  rw [min_eq_left hq,← mul_div_assoc,div_le_iff₀ (by linarith)]
  rw [pow_succ] at he
  have h := (le_div_iff₀ (by norm_num : (0:ℝ) < 1-1/2)).mp hl
  linarith [mul_le_mul_of_nonneg_left h (by positivity : 0 ≤ (4:ℝ)^r),
    mul_le_mul_of_nonneg_left hh hr.le]

theorem constructive (hc : 0 < c) (hd : 0 < D) (hy : 0 < Y)
    (hY : Y ≤ 1-c*D) (hx : D ≤ x) :
    4*D/(1+D)^2 ≤ (Y+c*x)/((1+c)*Y) := by
  have h1 : 0 < 1-c*D := by linarith
  have hs : 4*D*((1+c)*(1-c*D)) ≤ (1+D)^2 := by
    linarith [sq_nonneg (1-D-2*D*c)]
  apply le_trans (b := 1/((1+c)*(1-c*D)))
  · rw [div_le_div_iff₀ (by positivity) (by positivity),one_mul]
    exact hs
  rw [div_le_div_iff₀ (by positivity) (by positivity)]
  have h : Y ≤ (Y+c*x)*(1-c*D) := by
    linarith [mul_le_mul_of_nonneg_left hY (mul_pos hc hd).le,
      mul_le_mul_of_nonneg_left hx (mul_pos hc h1).le]
  linarith [mul_le_mul_of_nonneg_left h (by positivity : 0 ≤ 1+c)]

end Prices.Sharp
