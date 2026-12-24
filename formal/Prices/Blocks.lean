import Prices.Revelation
import Prices.Lower

/-! A binary family of actual lists. At each level the outside replies
are independent of the suffix. The loss is witnessed by an exact fill. -/

noncomputable section
namespace Prices.Batch

structure Block (s l d : ℝ) where
  rows : Rows
  loss : ℝ
  pos : positive rows
  weight : mass rows = 2*s
  moment : total rows = s*(2*l+d)
  inside : ∀ a ∈ rows, l ≤ a.2 ∧ a.2 ≤ l+d
  lo : 0 ≤ loss
  hi : loss ≤ s*d/6
  cert : ∃ x, l < x ∧ x < l+d ∧ ask rows x = (s,s*(l+d)-loss)

variable {s l d W ε v : ℝ} {n : ℕ}

theorem Block.outside (A B : Block s l d) (x : ℝ) (h : x < l ∨ l+d < x) :
    ask A.rows x = ask B.rows x := by
  cases h with
  | inl hx =>
    rw [Adversary.askAll (fun a ha => hx.le.trans (A.inside a ha).1),
        Adversary.askAll (fun a ha => hx.le.trans (B.inside a ha).1),
        A.weight,B.weight,A.moment,B.moment]
  | inr hx =>
    rw [Adversary.askNone (fun a ha => (A.inside a ha).2.trans_lt hx),
        Adversary.askNone (fun a ha => (B.inside a ha).2.trans_lt hx)]

def base (hs : 0 < s) (hd : 0 < d) : Block s l d where
  rows := [(s,l),(s,l+d)]
  loss := 0
  pos := by simp [positive,hs]
  weight := by simp [mass,two_mul]
  moment := by simp [total]; ring
  inside := by simp [hd.le]
  lo := le_rfl
  hi := by positivity
  cert := by
    have h : l < l+d/2 := by linarith
    have h' : l+d/2 < l+d := by linarith
    exact ⟨_,h,h',by simp [ask,not_le.mpr h,h'.le]⟩

structure Shift (s l d : ℝ) where
  start : ℝ
  a : ℝ
  b : ℝ
  drop : ℝ
  start_gt : l < start
  last_lt : start+d/6 < l+d
  left : s/8 < a ∧ a < s
  right : s/8 < b ∧ b < s
  eq1 : a*(start-l) = drop
  eq2 : b*(l+d-(start+d/6)) = drop
  gap : 0 ≤ drop ∧ drop ≤ 3*s*d/20

def lift (r : Shift s l d) (A : Block (s/8) r.start (d/6)) : Block s l d where
  rows := (s-r.a,l)::(r.a-s/8,r.start)::(r.b-s/8,r.start+d/6)::(s-r.b,l+d)::A.rows
  loss := r.drop + A.loss
  pos := by simp [positive, A.pos,r.left.1,r.left.2,r.right.1,r.right.2]
  weight := by simp only [mass,A.weight]; ring
  moment := by simp only [total,A.moment]; linarith [r.eq1,r.eq2]
  inside := by
    simp only [List.forall_mem_cons]
    have := r.start_gt
    have := r.last_lt
    refine ⟨⟨le_rfl,?_⟩,⟨?_,?_⟩,⟨?_,?_⟩,⟨?_,le_rfl⟩,?_⟩
    all_goals try linarith
    intro a ha
    constructor <;> linarith [A.inside a ha,r.last_lt,r.start_gt]
  lo := add_nonneg r.gap.1 A.lo
  hi := by linarith [A.hi,r.gap.2,A.lo]
  cert := by
    obtain ⟨x,h1,h2,hq⟩ := A.cert
    have hl := r.start_gt.trans h1
    have hr := h2.trans r.last_lt
    refine ⟨x,hl,hr,?_⟩
    simp only [ask,if_neg (not_le.mpr hl), if_neg (not_le.mpr h1),
      if_pos h2.le,if_pos hr.le,hq,Prod.mk.injEq]
    constructor <;> linarith [r.eq2]

def L (l : ℝ) (hs : 0 < s) (hd : 0 < d) : Shift s l d :=
  ⟨l+d/6,3*s/4,3*s/16,s*d/8,by linarith,by linarith,
   by constructor <;> linarith,by constructor <;> linarith,
   by ring,by ring,by constructor <;> linarith [mul_pos hs hd]⟩

def R (l : ℝ) (hs : 0 < s) (hd : 0 < d) : Shift s l d :=
  ⟨l+2*d/3,9*s/40,9*s/10,3*s*d/20,by linarith,by linarith,
   by constructor <;> linarith,by constructor <;> linarith,
   by ring,by ring,by constructor <;> linarith [mul_pos hs hd]⟩

def SameOutside (embed : Block s l d → Sample W) :=
  ∀ A B x, ask A.rows x = ask B.rows x → ask (embed A).rows x = ask (embed B).rows x

theorem family (hs : 0 < s) (hd : 0 < d) (he : 0 ≤ ε) (hsd : ε*48^n < s*d)
    (embed : Block s l d → Sample W) (fixed : SameOutside embed)
    (pay : ∀ A, (embed A).value = v-A.loss) (hv : v ≤ 1) :
    ∃ xs, Hidden ε n l (l+d) xs ∧ ∀ t ∈ xs, ∃ A, t = embed A := by
  induction n generalizing s l d v with
  | zero =>
    exact ⟨[embed (base hs hd)],.leaf _ _ _ (by linarith),by simp⟩
  | succ n ih =>
    rw [pow_succ] at hsd
    have sub (r : Shift s l d) :
        ∃ xs, Hidden ε n r.start (r.start+d/6) xs ∧
          ∀ t ∈ xs, ∃ A, t = embed (lift r A) := by
      apply ih (s := s/8) (d := d/6) (v := v-r.drop) (by positivity) (by positivity)
        (by linarith) (fun A => embed (lift r A))
      · intro A B x h
        apply fixed
        simp only [lift,ask,h]
      · intro A
        rw [pay]
        simp only [lift]
        ring
      · linarith [r.gap.1]
    obtain ⟨xs,hx,ex⟩ := sub (L l hs hd)
    obtain ⟨ys,hy,ey⟩ := sub (R l hs hd)
    have allm : ∀ t ∈ xs ++ ys, ∃ A, t = embed A := by
      intro t ht
      rcases List.mem_append.mp ht with h|h
      · obtain ⟨A,hA⟩ := ex t h
        exact ⟨_,hA⟩
      · obtain ⟨A,hA⟩ := ey t h
        exact ⟨_,hA⟩
    refine ⟨xs++ys,.fork (L l hs hd).start_gt.le ?_ (R l hs hd).last_lt.le hx hy ?_ ?_,allm⟩
    · simp only [L,R]; linarith
    · intro i hi j hj x h
      obtain ⟨A,rfl⟩ := allm i hi
      obtain ⟨B,rfl⟩ := allm j hj
      exact fixed A B x (A.outside B x h)
    · intro i hi j hj
      obtain ⟨A,rfl⟩ := ex i hi
      obtain ⟨B,rfl⟩ := ey j hj
      rw [pay,pay]
      have he' : ε < s*d/48 := by
        linarith [mul_le_mul_of_nonneg_left (one_le_pow₀ (by norm_num : (1:ℝ) ≤ 48) (n := n)) he]
      have hε := mul_le_mul_of_nonneg_left
        (show v - (lift (L l hs hd) A).loss ≤ 1 by linarith [(lift (L l hs hd) A).lo]) he
      simp only [lift,L,R] at hε ⊢
      linarith only [A.hi,B.lo,he',hε,mul_pos hs hd]

def rootRows (W : ℝ) (A : Block (1/2) 0 1) : Rows :=
  (W-3/2,-1/(W-3/2))::(1/2,1)::A.rows

theorem root_valid (hw : 2 ≤ W) (A : Block (1/2) 0 1) : Input (rootRows W A) W := by
  have hp : 0 < W-3/2 := by linarith
  simp [Input,rootRows,positive,mass,total,A.pos,A.weight,A.moment,hp,mul_div_cancel₀ _ hp.ne']
  norm_num

theorem root_opt (hw : 2 ≤ W) (A : Block (1/2) 0 1) :
    fill (rootRows W A) 1 (1-A.loss) ∧ (∀ p, fill (rootRows W A) 1 p → p ≤ 1-A.loss) := by
  obtain ⟨x,hx,hx',hq⟩ := A.cert
  have hneg : -1/(W-3/2) < 0 := div_neg_of_neg_of_pos (by norm_num) (by linarith)
  have h1 : x ≤ 1 := by linarith
  have he : ask (rootRows W A) x = (1,1-A.loss) := by
    simp [rootRows,ask,not_le.mpr (hneg.trans hx),h1,hq]
    constructor <;> ring
  have h := contact_ask _ (root_valid hw A).1 x
  rw [he] at h
  exact ⟨h.1,fun p hf => by simpa using h.2 _ p hf⟩

def top (hw : 2 ≤ W) (A : Block (1/2) 0 1) : Sample W :=
  ⟨_,1-A.loss,root_valid hw A,(root_opt hw A).1,(root_opt hw A).2⟩


theorem nested (W : ℝ) (hw : 2 ≤ W) (he : 0 ≤ ε) (hsd : ε*48^n < 1/2) :
    ∃ xs : List (Sample W), Hidden ε n 0 1 xs := by
  obtain ⟨xs,hx,_⟩ := family (v := 1) (l := 0) (s := 1/2) (d := 1) (by norm_num)
    (by norm_num) he (n := n) (by linarith) (top hw)
    (by intro A B x h; simp only [top,rootRows,ask,h]) (fun A => rfl) le_rfl
  exact ⟨xs,by simpa using hx⟩

end Prices.Batch
