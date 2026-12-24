import Prices.Protocol
import Prices.Lower

/-! A scale family by repeated mean-preserving splits of the maximum. -/

noncomputable section
namespace Prices.Batch.Scale

variable {W x ε : ℝ} {i j N : ℕ} {bs : List ℕ}

def u (j : ℕ) : ℝ := 4^j
def m (W : ℝ) (j : ℕ) : ℝ := W/(2*7^j)
def low (W : ℝ) : ℕ → Rows
  | 0 => [(W/2,-1)]
  | j+1 => (6*m W j/7,u j/2)::low W j
def rows (W : ℝ) (j : ℕ) := (m W j,u j)::low W j

theorem up (j : ℕ) : 0 < u j := by unfold u; positivity
theorem us (j : ℕ) : u (j+1) = 4*u j := by simp [u,pow_succ,mul_comm]
theorem ms (W : ℝ) (j : ℕ) : m W (j+1) = m W j/7 := by
  unfold m; rw [pow_succ]; ring
theorem um (h : i ≤ j) : u i ≤ u j := pow_le_pow_right₀ (by norm_num) h
theorem gap (h : i < j) : 4*u i ≤ u j := by rw [← us]; exact um h
theorem low_lt (W : ℝ) (j : ℕ) : ∀ a ∈ low W j, a.2 < u j := by
  induction j with
  | zero => norm_num [low,u]
  | succ j ih =>
    simp only [low,List.forall_mem_cons,us]
    constructor
    · linarith [up j]
    · intro a ha; linarith [ih a ha,up j]

theorem valid (hw : 0 < W) (j : ℕ) : Input (rows W j) W := by
  induction j with
  | zero =>
    simp [Input,rows,m,u,low,positive,mass,total,hw]
  | succ j ih =>
    have hm : 0 < m W j := by unfold m; positivity
    simp only [Input,rows,low,positive,mass,total,ms,us] at ih ⊢
    exact ⟨⟨by positivity,by positivity,ih.1.2⟩,by linarith [ih.2.1],by linarith [ih.2.2]⟩

theorem allLow (W : ℝ) (h : i ≤ j) (hx : x ≤ u i/2) : ask (rows W i) x = ask (rows W j) x := by
  induction j, h using Nat.le_induction with
  | base => rfl
  | succ j hij ih =>
    have h' := um hij
    have hp := up j
    rw [ih]
    simp only [rows,low,ms,us,ask,if_pos (show x ≤ u j by linarith),
      if_pos (show x ≤ 4*u j by linarith),if_pos (show x ≤ u j/2 by linarith),Prod.mk.injEq]
    constructor <;> ring

theorem noneHigh (W : ℝ) (hx : u j < x) : ask (rows W j) x = (0,0) := by
  apply Adversary.askNone
  exact List.forall_mem_cons.mpr ⟨hx,fun a ha => (low_lt W j a ha).trans hx⟩

def instanceAt (hw : 2*7^N ≤ W) (i : Fin (N+1)) : Sample W := by
  have pos : 0 < W := lt_of_lt_of_le (by positivity) hw
  have h := valid pos i.val
  have hm : 1 ≤ m W i := by
    rw [m,le_div_iff₀ (by positivity),one_mul]
    apply le_trans _ hw
    exact mul_le_mul_of_nonneg_left (pow_le_pow_right₀ (by norm_num) (Nat.le_of_lt_succ i.isLt))
      (by norm_num)
  refine ⟨_,u i,h,?_,?_⟩
  · refine ⟨1,zero_le_one,hm,?_⟩
    simpa using (extremes (low W i) h.1.2).1
  · intro p hf
    have hc := (contact_ask _ h.1 (u i)).2 _ _ hf
    simp [rows,ask,Adversary.askNone (low_lt W i.val)] at hc
    linarith

open Finset


variable {b : ℕ}
def exc (q : Fin b → ℝ) (i : Fin (N+1)) : Prop :=
  ∃ k, u i / 2 < q k ∧ q k ≤ u i
def large (q : Fin b → ℝ) (i : Fin (N+1)) := univ.filter fun k => u i < q k
def index (q : Fin b → ℝ) (i : Fin (N+1)) : Fin (b+1) :=
  ⟨(large q i).card, Nat.lt_succ_of_le (by simpa using card_filter_le univ (fun k => u i < q k))⟩

theorem exceptions (q : Fin b → ℝ) (S : Finset (Fin (N+1))) (h : ∀ i ∈ S, exc q i) :
    S.card ≤ b := by
  classical
  let f (i : Fin (N+1)) := if hi : i ∈ S then some (h i hi).choose else none
  have hinj : ∀ i ∈ S, ∀ j ∈ S, f i = f j → ¬ i.val < j.val := by
    intro i hi j hj he hij
    simp [f,hi,hj] at he
    have hx := (h i hi).choose_spec
    rw [he] at hx
    linarith [(h j hj).choose_spec,gap hij,up i]
  have hh : S.card ≤ (univ.image (@some (Fin b))).card := by
    apply card_le_card_of_injOn f
    · intro i hi; simp [f,hi]
    · intro i hi j hj he
      exact Fin.ext (le_antisymm (le_of_not_gt (hinj j hj i hi he.symm))
        (le_of_not_gt (hinj i hi j hj he)))
  simpa using hh.trans card_image_le

theorem same (q : Fin b → ℝ) (W : ℝ) {i j : Fin (N+1)} (ni : ¬ exc q i)
    (h : i.val ≤ j.val) (he : index q i = index q j) :
    (fun k => ask (rows W i) (q k)) = (fun k => ask (rows W j) (q k)) := by
  have eq : large q j = large q i := by
    refine eq_of_subset_of_card_le ?_ (congrArg Fin.val he).le
    intro k hk
    simp [large] at hk ⊢
    exact (um h).trans_lt hk
  funext k
  by_cases hk : u i < q k
  · have h' : k ∈ large q j := by rw [eq]; simp [large,hk]
    simp [large] at h'
    rw [noneHigh W hk,noneHigh W h']
  · exact allLow W h (le_of_not_gt fun hg => ni ⟨k,hg,le_of_not_gt hk⟩)

theorem cap_pos (bs : List ℕ) : 0 < capacity bs := by
  induction bs with
  | nil => exact Nat.zero_lt_one
  | cons _ _ ih => rw [capacity]; positivity

theorem count (hw : 2*7^N ≤ W) (he : ε ≤ 1/4) (p : Plan bs) (S : Finset (Fin (N+1)))
    (h : ∀ i ∈ S, Good ε p (instanceAt hw i)) : S.card + 1 ≤ 2*capacity bs := by
  classical
  induction bs generalizing S with
  | nil =>
    cases p with
    | stop y =>
      have bad : ∀ i ∈ S, ∀ j ∈ S, ¬ i.val < j.val := by
        intro i hi j hj hij
        have hs : (1-ε)*u j ≤ u i := (h j hj).1.trans (h i hi).2
        linarith [gap hij,up i,mul_le_mul_of_nonneg_right he (up j).le]
      have hx : S.card ≤ 1 := card_le_one.mpr (fun i hi j hj => Fin.ext (le_antisymm
        (le_of_not_gt (bad j hj i hi)) (le_of_not_gt (bad i hi j hj))))
      rw [capacity]; omega
  | cons b bs ih =>
    cases p with
    | step q next =>
      let E := S.filter (exc q)
      let T := S.filter fun i => ¬ exc q i
      have cover : S ⊆ E ∪ T := by
        intro i hi
        by_cases hn : exc q i <;> simp [E,T,hi,hn]
      have split := (card_le_card cover).trans (card_union_le E T)
      have small := exceptions q E fun _ hi => (mem_filter.mp hi).2
      have fiber (r : Fin (b+1)) :
          (T.filter fun i => index q i = r).card ≤ 2*capacity bs-1 := by
        let U := T.filter fun i => index q i = r
        by_cases hu : U.Nonempty
        · obtain ⟨i,hi⟩ := hu
          obtain ⟨hiT,hiR⟩ := mem_filter.mp hi
          have step := ih (next (fun k => ask (rows W i) (q k))) U (by
            intro j hj
            obtain ⟨hjT,hjR⟩ := mem_filter.mp hj
            have eq : (fun k => ask (rows W i) (q k)) = (fun k => ask (rows W j) (q k)) := by
              rcases le_total i.val j.val with hle | hle
              · exact same q W (mem_filter.mp hiT).2 hle (hiR.trans hjR.symm)
              · exact (same q W (mem_filter.mp hjT).2 hle (hjR.trans hiR.symm)).symm
            rw [eq]
            exact h j (mem_filter.mp hjT).1)
          exact Nat.le_sub_one_of_lt step
        · change U.card ≤ _
          simp [not_nonempty_iff_eq_empty.mp hu]
      have big := sum_le_sum (s := univ) (fun r _ => fiber r)
      rw [sum_card_fiberwise_eq_card_filter] at big
      simp at big
      have hp := cap_pos bs
      have eq : (b+1)*(2*capacity bs-1)+(b+1) = 2*((b+1)*capacity bs) := by
        rw [← Nat.mul_succ, Nat.succ_eq_add_one (2*capacity bs-1), Nat.sub_add_cancel (by omega : 1 ≤ 2*capacity bs)]
        ring
      rw [capacity]
      omega

end Prices.Batch.Scale
