prelude
import Init.Omega
import Init.Data.List.Basic
namespace AllHits
variable {I : Type}
inductive Tree (I : Type)
 | stop
 | ask (i : I) (l r : Tree I)

def legal (pool : I → Prop) : Nat → Tree I → Prop
 | 0, .stop => True
 | 0, .ask .. => False
 | _+1, .stop => False
 | k+1, .ask i l r => pool i ∧ legal (fun j => pool j ∧ j ≠ i) k l ∧ legal (fun j => pool j ∧ j ≠ i) k r

def clean (pool : I → Prop) : Nat → List I → Prop
 | 0, [] => True
 | 0, _::_ => False
 | _+1, [] => False
 | k+1, i::xs => pool i ∧ clean (fun j => pool j ∧ j ≠ i) k xs

def branch : Tree I → List I
 | .stop => []
 | .ask i _ r => i::branch r

def linear : List I → Tree I
 | [] => .stop
 | i::xs => .ask i (linear xs) (linear xs)

def play (w : I → Bool) : Tree I → List Bool
 | .stop => []
 | .ask i l r => w i :: (if w i then play w r else play w l)

def first : List Bool → Bool
 | [] => false
 | x::_ => x

def perfect : List Bool → Bool
 | [] => true
 | x::xs => x && perfect xs

def score (w : I → Bool) (p : Tree I) :=
 (first (play w p),perfect (play w p))

theorem valid (pool : I → Prop) (k : Nat) (p : Tree I) (h : legal pool k p) :
    clean pool k (branch p) := by
  induction p generalizing pool k with
  | stop => cases k <;> exact h
  | ask i l r il ir =>
    cases k with
    | zero => exact False.elim h
    | succ k =>
      rw [legal] at h
      exact ⟨h.1,ir _ k h.2.2⟩

theorem build (pool : I → Prop) (k : Nat) (s : List I) (h : clean pool k s) :
    legal pool k (linear s) := by
  induction s generalizing pool k with
  | nil => cases k <;> exact h
  | cons i l ih =>
    cases k with
    | zero => exact False.elim h
    | succ k =>
      rw [clean] at h
      exact ⟨h.1,ih _ k h.2,ih _ k h.2⟩

theorem same (w : I → Bool) (p : Tree I) :
    perfect (play w p) = perfect (play w (linear (branch p))) := by
  induction p with
  | stop => rfl
  | ask i l r il ir => cases e : w i <;> simp [play,perfect,linear,branch,e,ir]

theorem compress (pool : I → Prop) (k : Nat) (p : Tree I) (h : legal pool k p) :
    legal pool k (linear (branch p)) ∧ ∀ w, score w p = score w (linear (branch p)) := by
  refine ⟨build _ _ _ (valid pool k p h),?_⟩
  intro w
  unfold score
  rw [same w p]
  cases p <;> rfl

def pair (i : Bool × Bool) : Nat × Nat := (if i.1 then 1 else 0,if i.2 then 1 else 0)
def total (w : I → Bool) : List (Tree I) → Nat × Nat
 | [] => (0,0)
 | p::ps => let t := total w ps
            let v := pair (score w p)
            (t.1+v.1,t.2+v.2)
def allowed (pool : I → Prop) (k : Nat) : List (Tree I) → Prop
 | [] => True
 | p::l => legal pool k p ∧ allowed pool k l

theorem lottery (pool : I → Prop) (k : Nat) (ps : List (Tree I)) (h : allowed pool k ps) :
    ∃ ss : List (List I), ss.length = ps.length ∧ allowed pool k (ss.map linear) ∧
      ∀ w, total w ps = total w (ss.map linear) := by
  induction ps with
  | nil => exact ⟨[],rfl,True.intro,fun _ => rfl⟩
  | cons p l ih =>
    rw [allowed] at h
    obtain ⟨ss,e,ok,q⟩ := ih h.2
    obtain ⟨hp,eq⟩ := compress pool k p h.1
    refine ⟨branch p :: ss,?_,?_,?_⟩
    · simp only [List.length_cons,e]
    · exact ⟨hp,ok⟩
    · intro w
      simp only [List.map_cons,total,q w,eq w]
#check lottery
end AllHits
