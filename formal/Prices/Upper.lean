import Prices.Model
import Mathlib.Tactic.LinearCombination

noncomputable section
namespace Prices

/-- The three competing bounds on the guarantee for a normalized price t. -/
structure Design (α t r : ℝ) : Prop where
  pos : 0 < α
  small : α ≤ 1/2
  price : 0 < t
  less : t < 1
  gain : 0 < r
  unit : r ≤ 1
  square : r*(1+t)^2 = 4*t
  light : r*t ≤ α
  high : r ≤ 1-(1-α)*t

variable {α t r W A M P x m p u : ℝ}

theorem Design.caseLarge (d : Design α t r) (ha : 0 < A) (hm : A ≤ m)
    (hprice : A*x = t*P) (hpos : 0 ≤ p) (hmax : p ≤ P)
    (hupper : u ≤ p+(A-m)*x) : r*u ≤ (A/m)*p := by
  have hmp := ha.trans_le hm
  have ht := d.price
  have hr := d.gain
  have hc : 0 ≤ A^2 - r*m*A + r*m*(m-A)*t := by
    apply nonneg_of_mul_nonneg_left _ (show 0 < (1+t)^2 by positivity)
    linear_combination sq_nonneg (A*(1+t)-2*m*t) +
      (m*A-m*(m-A)*t) * d.square
  rw [div_mul_eq_mul_div]
  apply (le_div_iff₀ hmp).mpr
  apply le_of_mul_le_mul_left _ ha
  have haux : 0 ≤ r*m*(m-A)*t*(P-p) :=
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg hr.le hmp.le)
      (sub_nonneg.mpr hm)) ht.le) (sub_nonneg.mpr hmax)
  linear_combination r*m*A * hupper + (r*m*(A-m)) * hprice +
    haux + p * hc

theorem Design.caseSmall (d : Design α t r) (hα : α*M ≤ A) (ha : 0 < A) (hM : A < M)
    (hm : 0 ≤ m) (hml : m < A) (hp : 0 ≤ P) (hx : 0 ≤ x)
    (hprice : A*x = t*P) (hmax : p ≤ P) (hsup : P ≤ p+(M-m)*x)
    (hU : u ≤ P) (hV : u ≤ p+(A-m)*x) (hmin : m*x ≤ p) :
    r*u ≤ ((A-m)/(M-m))*P + (1-(A-m)/(M-m))*p := by
  let H := p+(A-m)*x
  have h0 : 0 ≤ H-t*P := by unfold H; linarith
  have h1 : H-t*P ≤ P := by unfold H; nlinarith
  have h2 : r*u ≤ α*P + (1-α)*(H-t*P) := by
    rcases le_total r (1-α) with hr|hr
    · have h3 : r*u ≤ r*H := mul_le_mul_of_nonneg_left hV d.gain.le
      linarith [mul_le_mul_of_nonneg_right d.light hp, mul_le_mul_of_nonneg_right hr h0]
    · have h3 : (1-α)*u ≤ (1-α)*H :=
        mul_le_mul_of_nonneg_left hV (by linarith [d.small])
      linarith [mul_le_mul_of_nonneg_right d.high hp,
        mul_le_mul_of_nonneg_left hU (sub_nonneg.mpr hr)]
  have h4 : M*(r*u) ≤ A*P + (M-A)*(p-m*x) := by
    have aux := mul_nonneg (sub_nonneg.mpr hα) (sub_nonneg.mpr h1)
    have aux' := mul_le_mul_of_nonneg_left h2 (ha.trans hM).le
    have : H-t*P = p-m*x := by unfold H; linarith
    rw [this] at aux aux'
    linarith
  have hden := sub_pos.mpr (hml.trans hM)
  have hdiff := sub_pos.mpr hM
  apply le_of_mul_le_mul_left _ (ha.trans hM)
  apply le_of_mul_le_mul_left _ hden
  have hiden : (M-m)*(M*((A-m)/(M-m)*P+(1-(A-m)/(M-m))*p)) =
      M*((A-m)*P+(M-A)*p) := by
    field_simp
  rw [hiden]
  linear_combination (M-m) * h4 + m*(M-A) * hsup

/-- On the side whose zero-price mass M is above the quota A, combine
the two quoted sets, or use a common fraction of the smaller tail. -/
def earned (A : ℝ) (left right : Reply) : ℝ :=
  if A ≤ right.1 then (A/right.1)*right.2
  else ((A-right.1)/(left.1-right.1))*left.2 +
    (1-(A-right.1)/(left.1-right.1))*right.2

theorem directed {F : ℝ → ℝ → Prop} {q s : Reply}
    (d : Design α t r) (f : Region F W) (ha : 0 < A) (had : α*W ≤ A)
    (c : Contact F 0 q) (hlarge : A ≤ q.1) (k : Contact F (t*q.2/A) s) :
    0 ≤ earned A q s ∧ F A (earned A q s) ∧
    ∀ v, F A v → r*v ≤ earned A q s := by
  have hP : 0 ≤ q.2 := by simpa using c.2 _ _ f.empty
  have hcomp : s.2 ≤ q.2 := by simpa using c.2 _ _ k.1
  have hprice : A*(t*q.2/A) = t*q.2 := by field_simp
  have ht := d.price
  have hx : 0 ≤ t*q.2/A := by positivity
  have hm := (f.bounds _ _ k.1).1
  have hn : s.1*(t*q.2/A) ≤ s.2 := by linarith [k.2 _ _ f.empty]
  have hp := (mul_nonneg hm hx).trans hn
  unfold earned
  split
  next h =>
    have hmp := ha.trans_le h
    have h0 := div_nonneg ha.le hmp.le
    have h1 := (div_le_one hmp).mpr h
    refine ⟨mul_nonneg h0 hp, ?_, fun v hv =>
      d.caseLarge ha h hprice hp hcomp (k.2 _ _ hv)⟩
    have he := f.mix k.1 f.empty h0 h1
    simpa [div_mul_cancel₀ _ hmp.ne'] using he
  next h =>
    have hlt := lt_of_not_ge h
    have hden := sub_pos.mpr (hlt.trans_le hlarge)
    have h0 := div_nonneg (sub_nonneg.mpr hlt.le) hden.le
    have h1 : (A-s.1)/(q.1-s.1) ≤ 1 := (div_le_one hden).mpr (sub_le_sub_right hlarge s.1)
    have hf := f.mix c.1 k.1 h0 h1
    have eq : (A-s.1)/(q.1-s.1)*q.1+(1-(A-s.1)/(q.1-s.1))*s.1 = A := by
      field_simp
      ring
    rw [eq] at hf
    refine ⟨add_nonneg (mul_nonneg h0 hP) (mul_nonneg (sub_nonneg.mpr h1) hp), hf, ?_⟩
    intro v hv
    have hu : v ≤ q.2 := by simpa using c.2 _ _ hv
    rcases hlarge.eq_or_lt with e|e
    · rw [e, div_self (by linarith : q.1-s.1 ≠ 0)]
      simpa using (mul_le_mul_of_nonneg_left hu d.gain.le).trans
        (show r*q.2 ≤ q.2 by nlinarith [d.unit])
    · exact d.caseSmall ((mul_le_mul_of_nonneg_left (f.bounds _ _ c.1).2 d.pos.le).trans had)
        ha e hm hlt hP hx hprice hcomp (k.2 _ _ c.1) hu (k.2 _ _ hv) hn


/-- Uses the mean first. The second quote is on the side determined by the
first mass. Both prices are in coordinates centered at the known mean. -/
def two (W A t : ℝ) : Rule where
  first := 0
  second q := if A ≤ q.1 then t*q.2/A else -(t*q.2/(W-A))
  output q s := if A ≤ q.1 then earned A q s
                else earned (W-A) (flipQ W q) (flipQ W s)

theorem Design.achieved (d : Design α t r) (hw : 0 < W)
    (hl : α*W ≤ A) (hu : α*W ≤ W-A) : Attains W A r (two W A t) := by
  intro xs h
  have ha := mul_pos d.pos hw
  have c := contact_ask xs h.1 0
  simp only [Rule.value, two]
  split
  next he =>
    exact directed d h.region (ha.trans_le hl) hl c he (contact_ask xs h.1 _)
  next he =>
    have c' : Contact (rev W (fill xs)) 0 (flipQ W (ask xs 0)) :=
      Contact.rev (by simpa using c)
    have hq : W-A ≤ (flipQ W (ask xs 0)).1 := by simp only [flipQ]; linarith
    have ans := directed d h.region.rev (ha.trans_le hu) hu c' hq
      (Contact.rev (contact_ask xs h.1 _))
    simpa only [rev, flipQ, sub_sub_cancel] using ans
end Prices
