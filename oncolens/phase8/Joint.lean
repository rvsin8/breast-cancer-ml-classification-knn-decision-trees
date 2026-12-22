prelude
import Init.Omega
import Init.Data.List.Basic
namespace Bridge
variable {I : Type} [DecidableEq I]
inductive Tree (I : Type)
 | leaf
 | ask (i : I) (l r : Tree I)

inductive Full : List I → Tree I → Prop
 | leaf : Full [] .leaf
 | ask {xs ys : List I} {i : I} {l r : Tree I} :
    xs.Perm (i::ys) → i ∉ ys → Full ys l → Full ys r → Full xs (.ask i l r)

def set (w : I → Bool) (i : I) (b : Bool) : I → Bool :=
  fun j => if j = i then b else w j

def cube (active : I → Bool) (f : (I → Bool) → Nat) :
    List I → (I → Bool) → Nat
 | [], w => f w
 | i::xs, w => cube active f xs (set w i false) +
    if active i then cube active f xs (set w i true) else 0

theorem commute (w : I → Bool) (i j : I) (b c : Bool) (h : i ≠ j) :
    set (set w i b) j c = set (set w j c) i b := by
  funext k
  by_cases e : k = i
  · subst k
    simp [set,h]
  · simp [set,e]

theorem perm (a : I → Bool) (f : (I → Bool) → Nat)
    {xs ys : List I} (h : xs.Perm ys) (w : I → Bool) :
    cube a f xs w = cube a f ys w := by
  induction h generalizing w with
  | nil => rfl
  | cons i h ih => simp only [cube,ih]
  | swap i j t =>
    by_cases e : i = j
    · subst j; rfl
    · simp only [cube,commute w i j _ _ e]
      cases a i <;> cases a j <;> simp <;> omega
  | trans _ _ l r => exact Eq.trans (l w) (r w)

omit [DecidableEq I] in
@[simp] theorem consmem {i j : I} {xs : List I} : i ∈ j::xs ↔ i = j ∨ i ∈ xs := by
  constructor
  · intro h
    cases h with
    | head => exact Or.inl rfl
    | tail _ h => exact Or.inr h
  · intro h
    cases h with
    | inl e => subst i; exact .head _
    | inr e => exact .tail _ e

theorem force (a : I → Bool) (f : (I → Bool) → Nat)
    (i : I) (b : Bool) (xs : List I) (w : I → Bool)
    (h : i ∉ xs) (e : w i = b) :
    cube a f xs w = cube a (fun z => f (set z i b)) xs w := by
  induction xs generalizing w with
  | nil =>
    have he : set w i b = w := by
      funext j
      by_cases eq : j = i
      · subst j; simp [set,e]
      · simp [set,eq]
    simp [cube,he]
  | cons j xs ih =>
    simp at h
    rw [cube,cube,ih (set w j false) h.2 (by simp [set,h.1,e]),
      ih (set w j true) h.2 (by simp [set,h.1,e])]

def words (f : List Bool → Nat) : Nat → Nat
 | 0 => f []
 | n+1 => words (fun x => f (false::x)) n + words (fun x => f (true::x)) n

def count (a : I → Bool) : List I → Nat
 | [] => 0
 | i::xs => (if a i then 1 else 0) + count a xs

omit [DecidableEq I] in
theorem countPerm (a : I → Bool) {xs ys : List I} (h : xs.Perm ys) :
    count a xs = count a ys := by
  induction h with
  | nil => rfl
  | cons i h ih => simp only [count,ih]
  | swap i j t => simp only [count]; omega
  | trans _ _ l r => exact Eq.trans l r

def play (a w : I → Bool) : Tree I → List Bool
 | .leaf => []
 | .ask i l r =>
    let rest := if a i then (if w i then play a w r else play a w l) else play a w l
    if a i then w i :: rest else rest

omit [DecidableEq I] in
theorem member {xs ys : List I} (h : xs.Perm ys) (i : I) :
    i ∈ xs ↔ i ∈ ys := by
  induction h with
  | nil => rfl
  | cons x _ ih => simp only [consmem,ih]
  | swap x y l => simp only [consmem,or_left_comm]
  | trans _ _ l r => exact Iff.trans l r

theorem outside (a : I → Bool) {xs : List I} {p : Tree I}
    (hp : Full xs p) (i : I) (h : i ∉ xs) (b : Bool) (w : I → Bool) :
    play a (set w i b) p = play a w p := by
  induction hp with
  | leaf => rfl
  | @ask xs ys j l r pm _ _ _ il ir =>
    have no : i ∉ j::ys := fun g => h ((member pm i).mpr g)
    simp at no
    have ne : j ≠ i := Ne.symm no.1
    have eq : set w i b j = w j := by simp [set,ne]
    simp only [play,eq,il no.2,ir no.2]

theorem uniform (a : I → Bool) {xs : List I} {p : Tree I}
    (hp : Full xs p) (f : List Bool → Nat) (w : I → Bool) :
    cube a (fun z => f (play a z p)) xs w = words f (count a xs) := by
  induction hp generalizing f w with
  | leaf => rfl
  | @ask xs ys i l r pm no hl hr il ir =>
    rw [perm a _ pm,countPerm a pm,cube,count]
    rw [force a _ i false ys _ no (by simp [set]),force a _ i true ys (set w i true) no (by simp [set])]
    have eq : ∀ z b, set z i b i = b := by intros; simp [set]
    cases ha : a i with
    | false =>
      simp only [play,eq,ha,Bool.false_eq_true,if_false,outside a hl i no,Nat.zero_add,Nat.add_zero]
      exact il f _
    | true =>
      simp only [play,eq,ha,Bool.false_eq_true,if_false,if_true,outside a hl i no,outside a hr i no]
      rw [Nat.add_comm 1,words,il (fun x => f (false::x)),ir (fun x => f (true::x))]
#check uniform
end Bridge
namespace Bridge
variable {I : Type}
def times : List Bool → Nat → List Nat
 | [], _ => []
 | b::bs, t => if b then t::times bs (t+1) else times bs (t+1)

def actual (a w : I → Bool) : Tree I → Nat → List Nat
 | .leaf, _ => []
 | .ask i l r, t => if a i && w i then t :: actual a w r (t+1) else actual a w l (t+1)

-- Until the first hit use the all-negative branch. Then spend every
-- subsequent query inside the active group.
def ideal (a : I → Bool) : Tree I → List Bool → Nat → List Nat
 | .leaf, _, _ => []
 | .ask i l _, s, t =>
    if a i then match s with
      | [] => []
      | false::xs => ideal a l xs (t+1)
      | true::xs => t :: times xs (t+1)
    else ideal a l s (t+1)

inductive Early : List Nat → List Nat → Prop
 | nil : Early [] []
 | cons {i j : Nat} {x y : List Nat} : i ≤ j → Early x y → Early (i::x) (j::y)

theorem late (a w : I → Bool) (p : Tree I) (s t : Nat) (h : s ≤ t) :
    Early (times (play a w p) s) (actual a w p t) := by
  induction p generalizing s t with
  | leaf => exact .nil
  | ask i l r il ir =>
    cases e : a i with
    | false =>
      simp [play,actual,e]
      exact il s (t+1) (by omega)
    | true =>
      cases g : w i with
      | false =>
        simp [play,actual,times,e,g]
        exact il (s+1) (t+1) (by omega)
      | true =>
        simp [play,actual,times,e,g]
        exact .cons h (ir (s+1) (t+1) (by omega))

theorem dominant (a w : I → Bool) (p : Tree I) (t : Nat) :
    Early (ideal a p (play a w p) t) (actual a w p t) := by
  induction p generalizing t with
  | leaf => exact .nil
  | ask i l r il ir =>
    cases e : a i with
    | false =>
      simp [play,actual,ideal,e]
      exact il (t+1)
    | true =>
      cases g : w i with
      | false =>
        simp [play,actual,ideal,e,g]
        exact il (t+1)
      | true =>
        simp [play,actual,ideal,e,g]
        exact .cons (Nat.le_refl _) (late a w r (t+1) (t+1) (Nat.le_refl _))

variable [DecidableEq I]
theorem monoCube (a : I → Bool) (f g : (I → Bool) → Nat) (h : ∀ w, f w ≤ g w)
    (xs : List I) (w : I → Bool) : cube a f xs w ≤ cube a g xs w := by
  induction xs generalizing w with
  | nil => exact h w
  | cons i xs ih =>
    cases e : a i <;> simp [cube,e]
    · exact ih _
    · exact Nat.add_le_add (ih _) (ih _)

theorem reduction (a : I → Bool) {xs : List I} {p : Tree I}
    (hp : Full xs p) (u : List Nat → Nat)
    (early : ∀ x y, Early x y → u y ≤ u x) (w : I → Bool) :
    cube a (fun z => u (actual a z p 1)) xs w ≤
      words (fun s => u (ideal a p s 1)) (count a xs) := by
  rw [← uniform a hp _ w]
  exact monoCube _ _ _ (fun z => early _ _ (dominant a z p 1)) _ _
#check reduction
end Bridge
namespace Bridge
variable {I : Type}
def R (u : List Nat → Nat) (j t : Nat) :=
  words (fun s => u (t::times s (t+1))) j

theorem endBit (f : List Bool → Nat) (n : Nat) :
    words f (n+1) = words (fun s => f (s ++ [false])) n +
      words (fun s => f (s ++ [true])) n := by
  induction n generalizing f with
  | zero => rfl
  | succ n ih =>
    rw [words,ih (fun s => f (false::s)),ih (fun s => f (true::s))]
    simp only [words,List.cons_append]
    omega

theorem pad (s : List Bool) (t : Nat) : times (s ++ [false]) t = times s t := by
  induction s generalizing t with
  | nil => rfl
  | cons b s ih => simp only [List.cons_append,times,ih]

theorem earlier (s : List Bool) (t : Nat) : Early (times s t) (times s (t+1)) := by
  induction s generalizing t with
  | nil => exact .nil
  | cons b s ih =>
    cases b with
    | false => exact ih (t+1)
    | true => exact .cons (Nat.le_succ _) (ih (t+1))

theorem wordsLe (f g : List Bool → Nat) (h : ∀ x, f x ≤ g x) (n : Nat) :
    words f n ≤ words g n := by
  induction n generalizing f g with
  | zero => exact h []
  | succ n ih =>
    rw [words,words]
    exact Nat.add_le_add (ih _ _ (fun x => h (false::x))) (ih _ _ (fun x => h (true::x)))

theorem monge (u : List Nat → Nat) (h : ∀ x y, Early x y → u y ≤ u x)
    (j k t : Nat) (le : j ≤ k) :
    R u j t + R u k (t+1) ≤ R u k t + R u j (t+1) := by
  induction k with
  | zero =>
    have eq : j = 0 := by omega
    subst j; exact Nat.le_refl _
  | succ k ih =>
    by_cases eq : j = k+1
    · subst j; exact Nat.le_refl _
    have prev := ih (by omega)
    have inc : ∀ s, R u (k+1) s = R u k s +
        words (fun x => u (s::times (x ++ [true]) (s+1))) k := by
      intro s
      unfold R
      rw [endBit]
      simp only [pad]
    have add := wordsLe (fun x => u ((t+1)::times (x ++ [true]) (t+1+1)))
      (fun x => u (t::times (x ++ [true]) (t+1)))
      (fun x => h _ _ (.cons (Nat.le_succ _) (earlier _ _))) k
    rw [inc (t+1),inc t]
    omega

def put (x : Nat) : List Nat → List Nat
 | [] => [x]
 | y::ys => if y ≤ x then x::y::ys else y::put x ys

def order : List Nat → List Nat
 | [] => []
 | i::xs => put i (order xs)

def val (u : List Nat → Nat) (t : Nat) : List Nat → Nat
 | [] => 0
 | i::xs => R u i t + val u (t+1) xs

theorem move (u : List Nat → Nat) (h : ∀ x y, Early x y → u y ≤ u x)
    (i : Nat) (xs : List Nat) (t : Nat) :
    val u t (i::xs) ≤ val u t (put i xs) := by
  induction xs generalizing t with
  | nil => exact Nat.le_refl _
  | cons j xs ih =>
    by_cases e : j ≤ i
    · simp [put,e]
    · have m := monge u h i j t (by omega)
      have a := ih (t+1)
      simp only [put,if_neg e,val] at *
      omega

theorem improve (u : List Nat → Nat) (h : ∀ x y, Early x y → u y ≤ u x)
    (xs : List Nat) (t : Nat) : val u t xs ≤ val u t (order xs) := by
  induction xs generalizing t with
  | nil => exact Nat.le_refl _
  | cons i xs ih =>
    exact Nat.le_trans (Nat.add_le_add_left (ih (t+1)) (R u i t)) (move u h i (order xs) t)

def zeroPath : Tree I → List I
 | .leaf => []
 | .ask i l _ => i::zeroPath l

def localVal (u : List Nat → Nat) (a : I → Bool) (t : Nat) : List I → Nat
 | [] => 0
 | i::xs => (if a i then R u (count a xs) t else 0) + localVal u a (t+1) xs

theorem expand (u : List Nat → Nat) (z : u [] = 0) (a : I → Bool)
    (p : Tree I) (t : Nat) :
    words (fun s => u (ideal a p s t)) (count a (zeroPath p)) =
      localVal u a t (zeroPath p) := by
  induction p generalizing t with
  | leaf => exact z
  | ask i l r il ir =>
    cases e : a i with
    | false =>
      simp only [zeroPath,count,e,Bool.false_eq_true,if_false,Nat.zero_add,localVal,ideal]
      exact il (t+1)
    | true =>
      rw [zeroPath,count,if_pos e,Nat.add_comm 1,words,localVal,if_pos e]
      simp only [ideal,e,if_true]
      rw [il (t+1),Nat.add_comm]
      rfl

def sum {A : Type} (f : A → Nat) : List A → Nat
 | [] => 0
 | i::xs => f i + sum f xs

def owner (i : I) (as' : List (I → Bool)) := sum (fun a => if a i then 1 else 0) as'
def rank (i : I) (xs : List I) (as' : List (I → Bool)) :=
    sum (fun a => if a i then count a xs else 0) as'
def ranks (as' : List (I → Bool)) : List I → List Nat
 | [] => []
 | i::xs => rank i xs as' :: ranks as' xs

theorem single (i : I) (xs : List I) (as' : List (I → Bool)) (f : Nat → Nat)
    (h : owner i as' ≤ 1) :
    sum (fun a => if a i then f (count a xs) else 0) as' =
      (if owner i as' = 1 then f (rank i xs as') else 0) ∧
    (owner i as' = 0 → rank i xs as' = 0) := by
  unfold owner rank at *
  induction as' with
  | nil => simp [sum]
  | cons a l ih =>
    rw [sum] at h
    have aux := ih (by omega)
    cases e : a i with
    | false => simpa [sum,e] using aux
    | true =>
      simp only [e,if_true] at h
      have zero : sum (fun b => if b i then 1 else 0) l = 0 := by omega
      have v := aux.1
      rw [zero] at v
      simp [sum,e,zero,aux.2 zero,v]

theorem sumPlus {A : Type} (f g : A → Nat) (xs : List A) :
    sum (fun x => f x + g x) xs = sum f xs + sum g xs := by
  induction xs with
  | nil => rfl
  | cons i l ih => simp only [sum,ih]; omega

theorem collect (u : List Nat → Nat) (as' : List (I → Bool))
    (one : ∀ i, owner i as' = 1) (t : Nat) (xs : List I) :
    sum (fun a => localVal u a t xs) as' = val u t (ranks as' xs) := by
  induction xs generalizing t with
  | nil =>
    have empty : ∀ l : List (I → Bool), sum (fun _ => 0) l = 0 := by
      intro l; induction l with
      | nil => rfl
      | cons i l ih => simp [sum,ih]
    exact empty _
  | cons i xs ih =>
    have e := (single i xs as' (fun j => R u j t) (by rw [one]; exact Nat.le_refl _)).1
    rw [if_pos (one i)] at e
    simp only [localVal,ranks,val]
    rw [sumPlus (fun a => if a i then R u (count a xs) t else 0)
      (fun a => localVal u a (t+1) xs),e,ih]

theorem pathCount (a : I → Bool) {xs : List I} {p : Tree I} (hp : Full xs p) :
    count a xs = count a (zeroPath p) := by
  induction hp with
  | leaf => rfl
  | ask pm _ _ _ il ir => rw [countPerm a pm,count,il,zeroPath,count]

variable [DecidableEq I]
theorem ranked (u : List Nat → Nat) (z : u [] = 0)
    (h : ∀ x y, Early x y → u y ≤ u x) (as' : List (I → Bool))
    (one : ∀ i, owner i as' = 1) {xs : List I} {p : Tree I} (hp : Full xs p) :
    sum (fun a => cube a (fun w => u (actual a w p 1)) xs (fun _ => false)) as' ≤
      val u 1 (order (ranks as' (zeroPath p))) := by
  apply Nat.le_trans _ (improve u h _ _)
  rw [← collect u as' one]
  clear one
  induction as' with
  | nil => exact Nat.le_refl _
  | cons a l ih =>
    have e := reduction a hp u h (fun _ => false)
    rw [pathCount a hp,expand u z] at e
    exact Nat.add_le_add e ih
#check ranked
end Bridge
namespace Bridge
variable {I : Type}
theorem putSwap (x y : Nat) (l : List Nat) :
    put x (put y l) = put y (put x l) := by
  induction l with
  | nil =>
    by_cases h : x = y
    · subst y; rfl
    · by_cases e : x ≤ y
      · simp [put,e,show ¬ y ≤ x by omega]
      · simp [put,e,show y ≤ x by omega]
  | cons z l ih =>
    by_cases h : x = y
    · subst y; rfl
    · by_cases e : z ≤ x
      · by_cases d : z ≤ y
        · by_cases b : y ≤ x
          · simp [put,e,d,b,show ¬ x ≤ y by omega]
          · simp [put,e,d,b,show x ≤ y by omega]
        · simp [put,e,d,show ¬ x ≤ y by omega]
      · by_cases d : z ≤ y
        · simp [put,e,d,show ¬ y ≤ x by omega]
        · simp [put,e,d,ih]

def pack : Nat → List Nat → List Nat
 | 0, l => l
 | n+1, l => put n (pack n l)

theorem slide (x n : Nat) (l : List Nat) : pack n (put x l) = put x (pack n l) := by
  induction n with
  | zero => rfl
  | succ n ih => rw [pack,pack,ih,putSwap]

def bundle (xs : List I) : List (I → Bool) → List Nat
 | [] => []
 | a::l => pack (count a xs) (bundle xs l)

theorem insertCase (i : I) (xs : List I) (l : List (I → Bool)) (h : owner i l ≤ 1) :
    bundle (i::xs) l =
    (if owner i l = 1 then put (rank i xs l) (bundle xs l) else bundle xs l) := by
  induction l with
  | nil => rfl
  | cons a l ih =>
    have ho : owner i (a::l) = (if a i then 1 else 0) + owner i l := rfl
    have hr : rank i xs (a::l) = (if a i then count a xs else 0) + rank i xs l := rfl
    rw [ho] at h ⊢
    have hl : owner i l ≤ 1 := by omega
    rw [hr,bundle,bundle,count,ih hl]
    cases e : a i with
    | true =>
      simp only [e,if_true] at h
      have z : owner i l = 0 := by omega
      have r := (single i xs l id hl).2 z
      simp [z,r,Nat.add_comm 1,pack]
    | false =>
      by_cases b : owner i l = 1
      · simp [b,slide]
      · simp [b]

theorem canonical (l : List (I → Bool)) (one : ∀ i, owner i l = 1)
    (xs : List I) : order (ranks l xs) = bundle xs l := by
  induction xs with
  | nil =>
    clear one
    induction l with
    | nil => rfl
    | cons a l ih => exact ih
  | cons i xs ih =>
    rw [ranks,order,ih,insertCase i xs l (by rw [one]; exact Nat.le_refl _),if_pos (one i)]

theorem sameBundle (l : List (I → Bool)) {xs : List I} {p : Tree I} (hp : Full xs p) :
    bundle (zeroPath p) l = bundle xs l := by
  induction l with
  | nil => rfl
  | cons a l ih => rw [bundle,bundle,ih,pathCount a hp]

variable [DecidableEq I]
theorem universal (u : List Nat → Nat) (z : u [] = 0)
    (h : ∀ x y, Early x y → u y ≤ u x) (l : List (I → Bool))
    (one : ∀ i, owner i l = 1) {xs : List I} {p : Tree I} (hp : Full xs p) :
    sum (fun a => cube a (fun w => u (actual a w p 1)) xs (fun _ => false)) l ≤
      val u 1 (bundle xs l) := by
  have e := ranked u z h l one hp
  rw [canonical l one,sameBundle l hp] at e
  exact e
#check universal
end Bridge
namespace Bridge
variable {I : Type}

def Clean : List I → Prop
 | [] => True
 | i::xs => i ∉ xs ∧ Clean xs

theorem reflP (xs : List I) : xs.Perm xs := by
  induction xs with
  | nil => exact .nil
  | cons i xs ih => exact .cons i ih

theorem pass (i : I) (xs ys : List I) : (i::(xs ++ ys)).Perm (xs ++ (i::ys)) := by
  induction xs with
  | nil => exact reflP _
  | cons j xs ih => exact .trans (.swap j i _) (.cons j ih)

theorem fullPerm {xs ys : List I} {p : Tree I} (pm : xs.Perm ys) (h : Full ys p) :
    Full xs p := by
  cases h with
  | leaf =>
    have len : ∀ {x y : List I}, x.Perm y → x.length = y.length := by
      intro x y e
      induction e with
      | nil => rfl
      | cons i e ih => simp only [List.length_cons,ih]
      | swap => rfl
      | trans _ _ l r => exact l.trans r
    have z := len pm
    cases xs with
    | nil => exact .leaf
    | cons => simp at z
  | ask e no l r => exact .ask (.trans pm e) no l r

def linear : List I → Tree I
 | [] => .leaf
 | i::xs => .ask i (linear xs) (linear xs)

theorem linFull (xs : List I) (h : Clean xs) : Full xs (linear xs) := by
  induction xs with
  | nil => exact .leaf
  | cons i l ih =>
    rw [Clean] at h
    exact .ask (reflP _) h.1 (ih h.2) (ih h.2)

def drain (a : I → Bool) : List I → List I → Tree I
 | [], ys => linear ys
 | i::xs, ys => if a i then .ask i (drain a xs ys) (drain a xs ys)
    else drain a xs (i::ys)

theorem memAppend (i : I) (xs ys : List I) :
    i ∈ xs ++ ys ↔ i ∈ xs ∨ i ∈ ys := by
  induction xs with
  | nil =>
    constructor
    · exact fun h => Or.inr h
    · intro h
      cases h with
      | inl e => cases e
      | inr e => exact e
  | cons j xs ih => simp only [List.cons_append,consmem,ih,or_assoc]

theorem cleanPass (i : I) (xs ys : List I) (h : Clean (i::(xs ++ ys))) :
    Clean (xs ++ (i::ys)) := by
  induction xs with
  | nil => exact h
  | cons j xs ih =>
    simp only [List.cons_append,Clean,consmem,memAppend] at h
    rw [List.cons_append,Clean]
    constructor
    · rw [memAppend,consmem]
      intro e
      cases e with
      | inl e => exact h.2.1 (Or.inl e)
      | inr e =>
        cases e with
        | inl e => exact h.1 (Or.inl e.symm)
        | inr e => exact h.2.1 (Or.inr e)
    · apply ih
      rw [Clean,memAppend]
      exact ⟨fun e => h.1 (Or.inr e),h.2.2⟩

theorem drainFull (a : I → Bool) (xs ys : List I) (h : Clean (xs ++ ys)) :
    Full (xs ++ ys) (drain a xs ys) := by
  induction xs generalizing ys with
  | nil => exact linFull ys h
  | cons i xs ih =>
    rw [List.cons_append] at h ⊢
    rw [drain]
    split
    · rw [Clean] at h
      exact .ask (reflP _) h.1 (ih ys h.2) (ih ys h.2)
    · exact fullPerm (pass i xs ys) (ih _ (cleanPass i xs ys h))

theorem drained (a w : I → Bool) (xs ys : List I) (off : ∀ j, j ∈ ys → a j = false)
    (t : Nat) : actual a w (drain a xs ys) t = times (play a w (drain a xs ys)) t := by
  induction xs generalizing ys t with
  | nil =>
    rw [drain]
    induction ys generalizing t with
    | nil => rfl
    | cons i ys ih =>
      have e := off i (.head _)
      have q := ih (fun j hj => off j (.tail _ hj)) (t+1)
      have empty : ∀ l : List I, (∀ j, j ∈ l → a j = false) → play a w (linear l) = [] := by
        intro l
        induction l with
        | nil => intro; rfl
        | cons j l il =>
          intro ho
          simp [linear,play,ho j (.head _),il (fun k hk => ho k (.tail _ hk))]
      rw [empty (i::ys) off]
      rw [empty ys (fun j hj => off j (.tail _ hj))] at q
      simpa [actual,linear,e,times] using q
  | cons i xs ih =>
    cases e : a i with
    | false =>
      rw [drain,if_neg (by simp [e])]
      apply ih
      intro j hj
      rw [consmem] at hj
      cases hj with
      | inl eq => subst j; exact e
      | inr h => exact off j h
    | true =>
      have q := ih ys off (t+1)
      cases g : w i <;> simp [drain,actual,play,times,e,g,q]

def follow (grp : I → I → Bool) : List I → Tree I
 | [] => .leaf
 | i::xs => .ask i (follow grp xs) (drain (grp i) xs [])

theorem followFull (grp : I → I → Bool) (xs : List I) (h : Clean xs) :
    Full xs (follow grp xs) := by
  induction xs with
  | nil => exact .leaf
  | cons i xs ih =>
    rw [Clean] at h
    have e : xs ++ [] = xs := by
      clear h ih
      induction xs with
      | nil => rfl
      | cons j l il => rw [List.cons_append,il]
    have d := drainFull (grp i) xs [] (by rw [e]; exact h.2)
    rw [e] at d
    exact .ask (reflP _) h.1 (ih h.2) d

theorem tight (a w : I → Bool) (grp : I → I → Bool)
    (ok : ∀ i, a i = true → grp i = a) (xs : List I) (t : Nat) :
    actual a w (follow grp xs) t = ideal a (follow grp xs) (play a w (follow grp xs)) t := by
  induction xs generalizing t with
  | nil => rfl
  | cons i xs ih =>
    cases e : a i with
    | false => simp [follow,ideal,play,actual,e,ih]
    | true =>
      have d := drained a w xs [] (by intro j hj; cases hj) (t+1)
      cases g : w i <;> simp [follow,ideal,play,actual,e,g,ih,ok i e,d]

theorem followPath (grp : I → I → Bool) (xs : List I) : zeroPath (follow grp xs) = xs := by
  induction xs with
  | nil => rfl
  | cons i xs ih => rw [follow,zeroPath,ih]

variable [DecidableEq I]
theorem attain (u : List Nat → Nat) (z : u [] = 0) (l : List (I → Bool))
    (one : ∀ i, owner i l = 1) (grp : I → I → Bool)
    (ok : ∀ a, a ∈ l → ∀ i, a i = true → grp i = a)
    (xs : List I) (h : Clean xs) :
    sum (fun a => cube a (fun w => u (actual a w (follow grp xs) 1)) xs (fun _ => false)) l =
      val u 1 (ranks l xs) := by
  rw [← collect u l one]
  clear one
  induction l with
  | nil => rfl
  | cons a l ih =>
    have e := uniform a (followFull grp xs h)
      (fun s => u (ideal a (follow grp xs) s 1)) (fun _ => false)
    have loop := expand u z a (follow grp xs) 1
    rw [followPath] at loop
    rw [loop] at e
    have eq : (fun w => u (actual a w (follow grp xs) 1)) =
        (fun w => u (ideal a (follow grp xs) (play a w (follow grp xs)) 1)) := by
      funext w
      rw [tight a w grp (ok a (.head _))]
    rw [sum,sum,eq,e,ih (fun b hb => ok b (.tail _ hb))]
#check attain
end Bridge
namespace Bridge
variable {I : Type} [DecidableEq I]
def mass (u : List Nat → Nat) (l : List (I → Bool)) (xs : List I) (p : Tree I) :=
  sum (fun a => cube a (fun w => u (actual a w p 1)) xs (fun _ => false)) l

theorem sharp (u : List Nat → Nat) (z : u [] = 0)
    (early : ∀ x y, Early x y → u y ≤ u x)
    (l : List (I → Bool)) (one : ∀ i, owner i l = 1) (grp : I → I → Bool)
    (ok : ∀ a, a ∈ l → ∀ i, a i = true → grp i = a)
    (xs : List I) (h : Clean xs) (cyclic : order (ranks l xs) = ranks l xs) :
    (∀ p, Full xs p → mass u l xs p ≤ val u 1 (bundle xs l)) ∧
    (Full xs (follow grp xs) ∧ mass u l xs (follow grp xs) = val u 1 (bundle xs l)) := by
  refine ⟨fun p hp => universal u z early l one hp,followFull grp xs h,?_⟩
  unfold mass
  rw [attain u z l one grp ok xs h,← canonical l one xs,cyclic]
#check sharp
end Bridge
