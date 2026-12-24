import Prices.Upper
import Prices.Count

/-!
# Finite adversaries

All examples have unit quota, total mass W and a common negative atom.
The remaining block has mass M and total payoff P. Its scores lie in [0,B].
The scale P is chosen after the rule's first price is known, so the first
reply cannot distinguish the examples, even when that price is nonzero.
-/

noncomputable section
namespace Prices
namespace Adversary

variable {W M P B y x t r α C m H ε : ℝ} {l g : Rows} {f : Rule}

def Block (xs : Rows) (M P B : ℝ) : Prop :=
  positive xs ∧ mass xs = M ∧ total xs = P ∧
  ∀ a ∈ xs, 0 ≤ a.2 ∧ a.2 ≤ B

theorem askAll {xs : Rows} (h : ∀ a ∈ xs, x ≤ a.2) : ask xs x = (mass xs,total xs) := by
  induction xs with
  | nil => rfl
  | cons a xs ih =>
    rcases a with ⟨w,v⟩
    simp only [List.forall_mem_cons] at h
    simp only [ask, if_pos h.1, ih h.2, mass, total]

theorem askNone {xs : Rows} (h : ∀ a ∈ xs, a.2 < x) : ask xs x = (0,0) := by
  induction xs with
  | nil => rfl
  | cons a xs ih =>
    rcases a with ⟨w,v⟩
    simp only [List.forall_mem_cons] at h
    simp only [ask, if_neg (not_le.mpr h.1), ih h.2]

theorem Block.allQ (h : Block l M P B) (hx : x ≤ 0) : ask l x = (M,P) := by
  rw [askAll (fun a ha => hx.trans (h.2.2.2 a ha).1), h.2.1, h.2.2.1]

def attach (W M P : ℝ) (xs : Rows) := (W-M,-P/(W-M)) :: xs

def common (W M P F : ℝ) : Reply :=
  if 0 < F then (0,0) else if F ≤ -P/(W-M) then (W,0) else (M,P)

theorem Block.valid (h : Block l M P B) (hw : M < W) :
    Input (attach W M P l) W := by
  have h0 := sub_pos.mpr hw
  simp [Input,attach,positive,mass,total,h.1,h.2.1,h.2.2.1,h0,mul_div_cancel₀ _ h0.ne']

theorem Block.first (h : Block l M P B) (hw : M < W) (hp : 0 < P)
    (hf : 0 < x → B < x) : ask (attach W M P l) x = common W M P x := by
  have h0 := sub_pos.mpr hw
  have hn : -P/(W-M) < 0 := div_neg_of_neg_of_pos (by linarith) h0
  unfold common attach
  rw [ask]
  by_cases hx : 0 < x
  · rw [if_neg (not_le.mpr (hn.trans hx)), if_pos hx]
    exact askNone fun a ha => (h.2.2.2 a ha).2.trans_lt (hf hx)
  · rw [if_neg hx, h.allQ (le_of_not_gt hx)]
    simp [mul_div_cancel₀ _ h0.ne']

theorem collision (h : WithCount W 1 C f 4) (hw : M < W) (hp : 0 < P)
    (hf : 0 < f.first → B < f.first) (hl : Block l M P B) (hg : Block g M P B)
    (hx : x = f.second (common W M P f.first)) (he : 0 < x → ask l x = ask g x)
    (hy : 0 < y) (hq : ask l y = (m,P)) (hfill : fill g 1 H)
    (gap : P+(1-m)*y < C*H)
    (nL : l.length + 1 ≤ 4) (nG : g.length + 1 ≤ 4) : False := by
  have eq : ask l x = ask g x := by
    rcases le_or_gt x 0 with hn|hn
    · rw [hl.allQ hn, hg.allQ hn]
    exact he hn
  have same : f.value (attach W M P l) = f.value (attach W M P g) := by
    unfold Rule.value
    rw [hl.first hw hp hf, hg.first hw hp hf, ← hx]
    simp only [attach,ask,eq]
  have hW : 0 < W := by
    have pos := (fill_bounds hfill).2
    rw [hg.2.1] at pos
    linarith
  have il := hl.valid hw
  obtain ⟨v,hv,hv'⟩ := (h.shorten hW nL _ rfl il).2.1
  have bound := (contact_ask _ il.1 y).2 _ _ hv
  have hn : -P/(W-M) < 0 := div_neg_of_neg_of_pos (by linarith) (sub_pos.mpr hw)
  simp only [attach,ask, if_neg (not_le.mpr (hn.trans hy)),hq] at bound
  have feas : fill (attach W M P g) 1 H :=
    ⟨0,le_rfl,by linarith,by simpa using hfill⟩
  rw [same] at hv'
  exact (not_lt.mpr (((h.shorten hW nG _ rfl (hg.valid hw)).2.2 _ feas).trans (hv'.trans bound))) gap

/-- A second price at or below tP. Two small tails with equal aggregates.
The atom at tP is included when the rule chooses the endpoint. -/
theorem near (d : Design α t r) (hc : r < C) (h : WithCount W 1 C f 4)
    (hw : M < W) (hp : 0 < P) (hb : P ≤ B) (hf : 0 < f.first → B < f.first)
    (hm : 1 < m) (hM : m < M) (he : 2*m*t = 1+t)
    (hx : x = f.second (common W M P f.first)) (hs : x ≤ t*P) : False := by
  have ht := d.price
  have hu := d.less
  have hmp : 0 < m := by linarith
  have htP : 0 < t*P := mul_pos ht hp
  have hl : t*P < P/m := by
    rw [lt_div_iff₀ hmp]
    nlinarith [mul_lt_mul_of_pos_right (show m*t < 1 by linarith) hp]
  have hu' : P/m ≤ P := (div_le_iff₀ hmp).mpr (by nlinarith)
  let v := (1+t)*P/2
  have hv : t*P < v := by unfold v; nlinarith
  have hv' : v ≤ P := by unfold v; nlinarith
  have hvp := htP.trans hv
  have hsum : v + (m-1)*(t*P) = P := by
    unfold v
    linear_combination P/2 * he
  have hlp := htP.trans hl
  have hb' := hp.le.trans hb
  let l : Rows := [(m,P/m),(M-m,0)]
  let g : Rows := [(1,v),(m-1,t*P),(M-m,0)]
  have bl : Block l M P B := by
    simp [Block,l,positive,mass,total,hmp,sub_pos.mpr hM,
      mul_div_cancel₀ _ hmp.ne',hlp.le,hu'.trans hb,hb']
  have bg : Block g M P B := by
    simp [Block,g,positive,mass,total,hm,hM,hv'.trans hb,hvp.le,htP.le,
      hv.le.trans (hv'.trans hb),hb',hsum]
  refine collision (H := v) (m := m) h hw hp hf bl bg hx ?_ hlp ?_ ?_ ?_ (by simp [l]) (by simp [g])
  · intro hxp
    simp [l,g,ask,not_le.mpr hxp,hs,hs.trans hl.le,hs.trans hv.le,
      mul_div_cancel₀ _ hmp.ne',hsum]
  · simp [l,ask,not_le.mpr hlp,mul_div_cancel₀ _ hmp.ne']
  · refine ⟨1,by norm_num,le_rfl,0,le_rfl,by linarith,0,le_rfl,by linarith,?_⟩
    simp [fill]
  · have hid : m*(r*v) = P := by
      apply mul_left_cancel₀ (show 4*t ≠ 0 by positivity)
      unfold v
      linear_combination r*(1+t)*P * he + P * d.square
    have htgt : P/m = r*v := (div_eq_iff hmp.ne').mpr (by linarith)
    linarith [mul_lt_mul_of_pos_right hc hvp,mul_div_cancel₀ P hmp.ne']

/-- The second price is too high. At small quotas the entire block can
be hidden strictly below that price. -/
theorem farLight (d : Design α t r) (h : WithCount W 1 C f 4)
    (hw : M < W) (hp : 0 < P) (hf : 0 < f.first → P < f.first)
    (hM : 1 < M) (hmt : 1 < M*t) (hmc : 1 < M*(C*t))
    (hx : x = f.second (common W M P f.first)) (hs : t*P < x) : False := by
  have ht := d.price
  have hu := d.less
  have hm : 0 < M := by linarith
  have hd : 0 < M-1 := by linarith
  have htP := mul_pos ht hp
  have hub : t*P < P := by nlinarith
  have hL := div_pos hp hm
  have hlt : P/M < t*P := (div_lt_iff₀ hm).mpr (by
    linarith [mul_lt_mul_of_pos_right hmt hp])
  let z := (P-t*P)/(M-1)
  have hz : 0 < z := div_pos (by linarith) hd
  have hz' : z < t*P := (div_lt_iff₀ hd).mpr (by
    linarith [mul_lt_mul_of_pos_right hmt hp])
  have hz0 : (M-1)*z = P-t*P := mul_div_cancel₀ _ hd.ne'
  let l : Rows := [(M,P/M)]
  let g : Rows := [(1,t*P),(M-1,z)]
  have bl : Block l M P P := by
    simp [Block,l,positive,mass,total,hm,mul_div_cancel₀ _ hm.ne',hL.le,hlt.le.trans hub.le]
  have bg : Block g M P P := by
    simp [Block,g,positive,mass,total,hM,hz0,hz.le,hz'.le.trans hub.le,htP.le,hub.le]
  refine collision (m := M) (H := t*P) h hw hp hf bl bg hx ?_ hL ?_ ?_ ?_ (by simp [l]) (by simp [g])
  · intro _
    simp [l,g,ask,not_le.mpr hs,not_le.mpr (hlt.trans hs),not_le.mpr (hz'.trans hs)]
  · simp [l,ask,mul_div_cancel₀ _ hm.ne']
  · refine ⟨1,by norm_num,le_rfl,0,le_rfl,hd.le,?_⟩
    simp [fill]
  · have : P/M < C*(t*P) := (div_lt_iff₀ hm).mpr (by
      linarith [mul_lt_mul_of_pos_right hmc hp])
    linarith [mul_div_cancel₀ P hm.ne']

/-- At larger quotas a high price can reveal a small, exceptional atom.
Both lists have exactly the same exceptional atom. -/
theorem farHigh (d : Design α t r) (h : WithCount W 1 C f 4)
    (hw : M < W) (hp : 0 < P) (hf : 0 < f.first → P/ε < f.first)
    (hM : 1 < M) (he : 0 < ε) (he1 : ε < 1)
    (hmc : (1-C)*M < (1-ε)*(M-1)*t)
    (hx : x = f.second (common W M P f.first)) (hs : t*P < x) : False := by
  have ht := d.price
  have hu := d.less
  have hm : 0 < M := by linarith
  have hd : 0 < M-ε := by linarith
  have htP := mul_pos ht hp
  have hub : t*P < P := by nlinarith
  have hb : P ≤ P/ε := (le_div_iff₀ he).mpr (by nlinarith)
  let K := (1-ε)*(t*P)
  let J := (P-K)/ε
  let z := K/(M-ε)
  let y := K/M
  have hk : 0 < K := mul_pos (sub_pos.mpr he1) htP
  have hj : t*P < J := (lt_div_iff₀ he).mpr (by unfold K; linarith)
  have hj' : J ≤ P/ε := div_le_div_of_nonneg_right (by linarith) he.le
  have hj0 : ε*J = P-K := mul_div_cancel₀ _ he.ne'
  have hz : 0 < z := div_pos hk hd
  have hz' : z < t*P := (div_lt_iff₀ hd).mpr (by unfold K; nlinarith)
  have hz0 : (M-ε)*z = K := mul_div_cancel₀ _ hd.ne'
  have hy : 0 < y := div_pos hk hm
  have hyz : y ≤ z := div_le_div_of_nonneg_left hk.le hd (by linarith)
  have hyt := hyz.trans hz'.le
  have htb := hub.le.trans hb
  have h0 := hp.le.trans hb
  have hjp := htP.trans hj
  let l : Rows := [(ε,J),(M-ε,z)]
  let g : Rows := [(ε,J),(1-ε,t*P),(M-1,0)]
  have bl : Block l M P (P/ε) := by
    simp [Block,l,positive,mass,total,he,show ε < M by linarith,hj0,hz0,hjp.le,hj',
      hz.le,hz'.le.trans htb]
  have bg : Block g M P (P/ε) := by
    simp [Block,g,positive,mass,total,he,he1,hM,hj0,hjp.le,hj',htP.le,htb,h0,K]
  refine collision (m := M) (H := P) h hw hp hf bl bg hx ?_ hy ?_ ?_ ?_ (by simp [l]) (by simp [g])
  · intro hxp
    simp [l,g,ask,not_le.mpr hs,not_le.mpr (hz'.trans hs),not_le.mpr hxp]
  · simp [l,ask,hyt.trans hj.le,hyz,hj0,hz0]
  · refine ⟨ε,he.le,le_rfl,1-ε,by linarith,le_rfl,0,le_rfl,by linarith,?_⟩
    simp [fill,hj0,K]
  · apply lt_of_mul_lt_mul_left _ hm.le
    have hy0 : M*y = (1-ε)*(t*P) := mul_div_cancel₀ _ hm.ne'
    linear_combination P * hmc + (1-M) * hy0

end Adversary
open Adversary

variable {α t r C : ℝ}

/-- Either active constraint supplies the second pair. The adversary fixes
all parameters before observing the second price. -/
theorem Design.four (d : Design α t r) (ha : α*(1+t) < 2*t)
    (active : r*t = α ∨ r = 1-(1-α)*t) (hc : r < C) (f : Rule) :
    ¬ WithCount (1/α) 1 C f 4 := by
  intro h
  let W := 1/α
  let m := (1+t)/(2*t)
  have ht := d.price
  have hu := d.less
  have hα := d.pos
  have hw : 0 < W := by unfold W; positivity
  have hwα : W*α = 1 := div_mul_cancel₀ 1 hα.ne'
  have hm : 1 < m := (lt_div_iff₀ (by positivity : 0 < 2*t)).mpr (by linarith)
  have he : 2*m*t = 1+t := by unfold m; field_simp; ring
  have hmw : m < W := by
    unfold m W
    rw [div_lt_div_iff₀ (by positivity) hα]
    linarith
  rcases active with hL|hH
  · have hr : r < 1 := lt_of_mul_lt_mul_right
      (show r*(1+t)^2 < 1*(1+t)^2 by
        linarith [d.square,show 0 < (1-t)^2 by exact sq_pos_of_ne_zero (by linarith)])
      (by positivity)
    have h1 : 1/t < W := (div_lt_iff₀ ht).mpr (by
      linarith [mul_lt_mul_of_pos_left (mul_lt_mul_of_pos_right hr ht) hw,
        congrArg (W * ·) hL])
    have hct := mul_pos (d.gain.trans hc) ht
    have h2 : 1/(C*t) < W := (div_lt_iff₀ hct).mpr (by
      rw [← hL] at hwα
      linarith [mul_lt_mul_of_pos_left (mul_lt_mul_of_pos_right hc ht) hw])
    obtain ⟨M,hm',hw'⟩ := exists_between (max_lt hmw (max_lt h1 h2))
    obtain ⟨hM,h12⟩ := max_lt_iff.mp hm'
    obtain ⟨hmt,hmc⟩ := max_lt_iff.mp h12
    let P := if 0 < f.first then f.first/2 else 1
    have hp : 0 < P := by unfold P; split <;> linarith
    have hf : 0 < f.first → P < f.first := by intro hF; simp [P,hF]
    rcases le_or_gt (f.second (common W M P f.first)) (t*P) with hs|hs
    · exact near d hc h hw' hp le_rfl hf hm hM he rfl hs
    · exact farLight d h hw' hp hf (hm.trans hM) ((div_lt_iff₀ ht).mp hmt)
        ((div_lt_iff₀ hct).mp hmc) rfl hs
  · have hk : 0 < C+t-1 := by nlinarith [mul_pos hα ht]
    have h1 : t/(C+t-1) < W := (div_lt_iff₀ hk).mpr (by
      linarith [mul_lt_mul_of_pos_left hc hw,congrArg (W * ·) hH,congrArg (· * t) hwα])
    obtain ⟨M,hm',hw'⟩ := exists_between (max_lt hmw h1)
    obtain ⟨hM,hMc⟩ := max_lt_iff.mp hm'
    have hM1 := hm.trans hM
    have hd := mul_pos (sub_pos.mpr hM1) ht
    have hn : 0 < M*(C+t-1)-t := sub_pos.mpr ((div_lt_iff₀ hk).mp hMc)
    obtain ⟨ε,hε,hε'⟩ := exists_between (lt_min one_pos (div_pos hn hd))
    obtain ⟨he1,he2⟩ := lt_min_iff.mp hε'
    have hgap : (1-C)*M < (1-ε)*(M-1)*t := by linarith [(lt_div_iff₀ hd).mp he2]
    let P := if 0 < f.first then ε*(f.first/2) else 1
    have hp : 0 < P := by unfold P; split <;> positivity
    have hf : 0 < f.first → P/ε < f.first := by
      intro hF
      rw [div_lt_iff₀ hε]
      simp only [P,if_pos hF]
      nlinarith
    have hb : P ≤ P/ε := (le_div_iff₀ hε).mpr (by nlinarith)
    rcases le_or_gt (f.second (common W M P f.first)) (t*P) with hs|hs
    · exact near d hc h hw' hp hb hf hm hM he rfl hs
    · exact farHigh d h hw' hp hf hM1 hε he1 hgap rfl hs
end Prices
