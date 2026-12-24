import Prices.Model

/-! Splitting a positive weight into two identical scores changes no reply
and preserves the set of feasible payoffs at every quota. -/

noncomputable section
namespace Prices

def WithCount (W A r : ℝ) (f : Rule) (n : ℕ) : Prop :=
  ∀ xs : Rows, xs.length = n → Input xs W →
    0 ≤ f.value xs ∧ (∃ v, fill xs A v ∧ f.value xs ≤ v) ∧
    ∀ v, fill xs A v → r*v ≤ f.value xs

theorem Guarantees.withCount {W A r : ℝ} {f : Rule} (h : Guarantees W A r f) (n : ℕ) :
    WithCount W A r f n := fun xs _ => h xs

theorem duplicate {w v m p : ℝ} {xs : Rows} :
    fill ((w/2,v)::(w/2,v)::xs) m p ↔ fill ((w,v)::xs) m p := by
  constructor
  · rintro ⟨a,ha,ha',b,hb,hb',h⟩
    refine ⟨a+b,add_nonneg ha hb,by linarith,?_⟩
    convert h using 1 <;> ring
  · rintro ⟨a,ha,ha',h⟩
    refine ⟨a/2,by linarith,by linarith,a/2,by linarith,by linarith,?_⟩
    convert h using 1 <;> ring

theorem WithCount.shorten {W A r : ℝ} {f : Rule} {n k : ℕ}
    (h : WithCount W A r f n) (hw : 0 < W) (hkn : k ≤ n) : WithCount W A r f k := by
  induction hkn with
  | refl => exact h
  | @step n _ ih =>
    apply ih
    intro xs len hi
    cases xs with
    | nil => have eq : (0:ℝ) = W := hi.2.1; linarith
    | cons a xs =>
      rcases a with ⟨w,v⟩
      let ys : Rows := (w/2,v)::(w/2,v)::xs
      have hin : Input ys W := by
        obtain ⟨⟨hp,ht⟩,hm,hs⟩ := hi
        simp only [mass,total] at hm hs
        exact ⟨⟨by linarith,by linarith,ht⟩,by simp only [ys,mass]; linarith,
          by simp only [ys,total]; linarith⟩
      have eq (x : ℝ) : ask ys x = ask ((w,v)::xs) x := by
        by_cases hx : x ≤ v
        · simp [ys,ask,hx]
          constructor <;> ring
        · simp [ys,ask,hx]
      have ev : f.value ys = f.value ((w,v)::xs) := by
        unfold Rule.value
        rw [eq,eq]
      have ans := h ys (congrArg Nat.succ len) hin
      rw [ev] at ans
      obtain ⟨h0,⟨p,hp,hp'⟩,h1⟩ := ans
      exact ⟨h0,⟨p,duplicate.mp hp,hp'⟩,fun u hu => h1 u (duplicate.mpr hu)⟩

end Prices
