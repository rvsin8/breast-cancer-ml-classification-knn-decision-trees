prelude
import Init.Omega
import Init.Data.List.Basic

namespace Review
-- W is the set of full fixed worlds. Each query identifies one individual.
variable {I W : Type}
inductive Plan (I : Type) where
  | stop
  | ask (i : I) (no yes : Plan I)

def Legal (free : I → Prop) : Nat → Plan I → Prop
  | _, .stop => True
  | 0, .ask .. => False
  | b+1, .ask i l h =>
    free i ∧ Legal (fun j => free j ∧ j ≠ i) b l ∧ Legal (fun j => free j ∧ j ≠ i) b h
termination_by b _ => b

def hits (label : W → I → Bool) (w : W) : Plan I → Nat
  | .stop => 0
  | .ask i l h => if label w i then hits label w h + 1 else hits label w l

end Review
namespace Review
variable {I W : Type}
def path : Plan I → List I
 | .stop => []
 | .ask i l _ => i :: path l

def testList : List I → Plan I
 | [] => .stop
 | i :: rest => .ask i (testList rest) .stop

def clean (free : I → Prop) : List I → Prop
 | [] => True
 | i :: rest => free i ∧ clean (fun j => free j ∧ j ≠ i) rest

def covers (label : W → I → Bool) (w : W) : List I → Prop
 | [] => False
 | i :: rest => label w i = true ∨ covers label w rest

theorem first (label : W → I → Bool) (w : W) (p : Plan I) :
    0 < hits label w p ↔ covers label w (path p) := by
  induction p with
  | stop => simp [hits,path,covers]
  | ask i l h il ih =>
    cases e : label w i <;> simp [hits,path,covers,e,il]

theorem fromPlan (free : I → Prop) (b : Nat) (p : Plan I) (h : Legal free b p) :
    clean free (path p) ∧ (path p).length ≤ b := by
  induction b generalizing p free with
  | zero =>
    cases p with
    | stop => simp [path,clean]
    | ask i l r => simp [Legal] at h
  | succ b ih =>
    cases p with
    | stop => simp [path,clean]
    | ask i l r =>
      rw [Legal] at h
      obtain ⟨c,len⟩ := ih _ l h.2.1
      rw [path,clean,List.length_cons]
      exact ⟨⟨h.1,c⟩,Nat.succ_le_succ len⟩

theorem toPlan (free : I → Prop) (b : Nat) (xs : List I)
    (c : clean free xs) (len : xs.length ≤ b) :
    Legal free b (testList xs) ∧ path (testList xs) = xs := by
  induction xs generalizing free b with
  | nil => cases b <;> simp [testList,path,Legal]
  | cons i rest ih =>
    rw [clean] at c
    rw [List.length_cons] at len
    cases b with
    | zero => omega
    | succ b =>
      obtain ⟨v,e⟩ := ih _ b c.2 (by omega)
      rw [testList,Legal,path,e]
      exact ⟨⟨c.1,v,by simp [Legal]⟩,rfl⟩

-- No assumption on the incidence of positives in worlds.
theorem advice {M : Type} (label : W → I → Bool) (free : I → Prop)
    (b : Nat) :
    (∃ policy : M → Plan I, (∀ m, Legal free b (policy m)) ∧
      ∀ w, ∃ m, 0 < hits label w (policy m)) ↔
    (∃ blocks : M → List I, (∀ m, clean free (blocks m) ∧ (blocks m).length ≤ b) ∧
      ∀ w, ∃ m, covers label w (blocks m)) := by
  constructor
  · intro e
    obtain ⟨p,l,s⟩ := e
    refine ⟨fun m => path (p m),fun m => fromPlan _ _ _ (l m),?_⟩
    intro w
    obtain ⟨m,h⟩ := s w
    exact ⟨m,(first _ _ _).mp h⟩
  · intro e
    obtain ⟨blocks,c,h⟩ := e
    have z := fun m => toPlan free b (blocks m) (c m).1 (c m).2
    refine ⟨fun m => testList (blocks m),fun m => (z m).1,?_⟩
    intro w
    obtain ⟨m,t⟩ := h w
    refine ⟨m,(first _ _ _).mpr ?_⟩
    rw [(z m).2]
    exact t
#check advice
end Review
