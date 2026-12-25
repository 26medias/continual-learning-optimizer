import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.GCongr

/-! The squared potential on a left or right branch, in parent units.
The balanced cut is specified by its polynomial equation.
The oracle model, the minimax argument, and the limit are outside this file. -/

namespace Decay
variable {m x y r : ℝ}

theorem balance (hm : 0 < m) (hm' : m < 1) (hx' : x < 1)
    (eq : (1-m)^2*x^3 = m^2*(1-x)^3) :
    2*(1-m)*x^2 ≤ m*(1-x) := by
  have h := sub_pos.mpr hx'
  have k := sub_pos.mpr hm'
  have bound : 4*x*(1-x) ≤ 1 := by nlinarith [sq_nonneg (2*x-1)]
  have sq : (2*(1-m)*x^2)^2 ≤ (m*(1-x))^2 := by
    calc
      _ = 4*x*((1-m)^2*x^3) := by ring
      _ = (m*(1-x))^2 * (4*x*(1-x)) := by rw [eq]; ring
      _ ≤ _ := mul_le_of_le_one_right (sq_nonneg _) bound
  exact le_of_sq_le_sq sq (by positivity)

theorem left (hm : 0 < m) (hm' : m < 1) (hx' : x < 1)
    (eq : (1-m)^2*x^3 = m^2*(1-x)^3)
    (hr : 0 ≤ r) (hy : y ≤ x) (moment : r*(1-y) ≤ 1-m) :
    8*r^2*y*(x-y) ≤ m*(1-m) := by
  have hp := sub_pos.mpr hx'
  have hq := sub_pos.mpr hm'
  have hn : 0 ≤ 1-y := by linarith
  have e : 4*(1-x)*y*(x-y) ≤ x^2*(1-y)^2 := by
    linarith only [sq_nonneg (x-(2-x)*y)]
  have a := mul_le_mul_of_nonneg_left e (sq_nonneg r)
  have b := mul_le_mul_of_nonneg_left
    (pow_le_pow_left₀ (mul_nonneg hr hn) moment 2) (sq_nonneg x)
  have c := mul_le_mul_of_nonneg_right (balance hm hm' hx' eq) hq.le
  apply le_of_mul_le_mul_left _ hp
  linarith only [a, b, c]

theorem right (hm : 0 < m) (hm' : m < 1) (hx : 0 < x)
    (eq : (1-m)^2*x^3 = m^2*(1-x)^3)
    (hr : 0 ≤ r) (hy : x ≤ y) (moment : r*y ≤ m) :
    8*r^2*(1-y)*(y-x) ≤ m*(1-m) := by
  have h := left (m := 1-m) (x := 1-x) (y := 1-y)
    (by linarith) (by linarith) (by linarith)
    (by simpa only [sub_sub_cancel] using eq.symm) hr (by linarith)
    (by simpa only [sub_sub_cancel] using moment)
  linarith only [h]

#print axioms Decay.left
#print axioms Decay.right
end Decay
