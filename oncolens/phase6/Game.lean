prelude
import Init.Omega
import Init.Data.List.Basic

namespace Discovery

-- Offset vectors are encoded by any type A. width is their largest offset.
variable {A : Type}
def reward (n : Nat) (width : A → Nat) (f : A → Nat → Nat)
    (j t : Nat) : List A → Nat
  | [] => 0
  | x :: xs => (if j + width x ≤ n then f x t else 0) + reward n width f j t xs

theorem exchange (n : Nat) (w : A → Nat) (f : A → Nat → Nat)
    (early : ∀ x t, f x (t+1) ≤ f x t)
    (a b t : Nat) (h : b ≤ a) (xs : List A) :
    reward n w f a t xs + reward n w f b (t+1) xs ≤
    reward n w f b t xs + reward n w f a (t+1) xs := by
  induction xs with
  | nil => simp [reward]
  | cons x xs ih =>
    have e := early x t
    by_cases ha : a + w x ≤ n
    · have hb : b + w x ≤ n := by omega
      simp only [reward, if_pos ha, if_pos hb]
      omega
    · by_cases hb : b + w x ≤ n
      · simp only [reward, if_neg ha, if_pos hb]
        omega
      · simp only [reward, if_neg ha, if_neg hb]
        omega

def put (x : Nat) : List Nat → List Nat
  | [] => [x]
  | y :: ys => if x ≤ y then x :: y :: ys else y :: put x ys

def order : List Nat → List Nat
  | [] => []
  | a :: l => put a (order l)

def value (R : Nat → Nat → Nat) (t : Nat) : List Nat → Nat
  | [] => 0
  | j :: l => R j t + value R (t+1) l

def Good (R : Nat → Nat → Nat) : Prop :=
  ∀ a b t, b ≤ a → R a t + R b (t+1) ≤ R b t + R a (t+1)

theorem move (R : Nat → Nat → Nat) (g : Good R) (x : Nat)
    (ys : List Nat) (t : Nat) :
    value R t (x :: ys) ≤ value R t (put x ys) := by
  induction ys generalizing t with
  | nil => simp [put]
  | cons y ys ih =>
    by_cases h : x ≤ y
    · simp [put,h]
    · have e := g x y t (by omega)
      have i := ih (t+1)
      simp only [put, if_neg h, value] at *
      omega

theorem improve (R : Nat → Nat → Nat) (g : Good R)
    (l : List Nat) (t : Nat) : value R t l ≤ value R t (order l) := by
  induction l generalizing t with
  | nil => simp [order]
  | cons x xs ih =>
    exact Nat.le_trans (Nat.add_le_add_left (ih (t+1)) (R x t)) (move R g x (order xs) t)

theorem joint (n : Nat) (w : A → Nat) (f : A → Nat → Nat)
    (early : ∀ x t, f x (t+1) ≤ f x t)
    (xs : List A) (word cycle : List Nat) (valid : order word = cycle) :
    value (fun j t => reward n w f j t xs) 1 word ≤
    value (fun j t => reward n w f j t xs) 1 cycle := by
  rw [← valid]
  exact improve _ (fun a b t h => exchange n w f early a b t h xs) word 1

#check joint
end Discovery

namespace Discovery

-- Total payoff before division by the number of equally likely choices.
def total {X : Type} (f : X → Nat) : List X → Nat
  | [] => 0
  | a :: l => f a + total f l

theorem addTotal {X : Type} (f g : X → Nat) (xs : List X) :
    total (fun x => f x + g x) xs = total f xs + total g xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [total,ih]
    omega

theorem transpose {X Y : Type} (f : X → Y → Nat) (xs : List X) (ys : List Y) :
    total (fun x => total (f x) ys) xs =
    total (fun y => total (fun x => f x y) xs) ys := by
  induction xs with
  | nil =>
    change 0 = total (fun _ => 0) ys
    induction ys with
    | nil => rfl
    | cons y ys ih => simp only [total, Nat.zero_add]; exact ih
  | cons x xs ih =>
    change total (f x) ys + total (fun z => total (f z) ys) xs =
      total (fun y => f x y + total (fun z => f z y) xs) ys
    rw [ih, addTotal (f x) (fun y => total (fun z => f z y) xs)]

theorem cap {X : Type} (f : X → Nat) (xs : List X) (v : Nat)
    (h : ∀ x, f x ≤ v) : total f xs ≤ xs.length * v := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih =>
    have hx := h x
    simp only [total,List.length_cons,Nat.succ_mul]
    omega

theorem tooLarge {X : Type} (f : X → Nat) (xs : List X) (M v : Nat)
    (h : ∀ x, x ∈ xs → v < M * f x) (ne : xs ≠ []) :
    xs.length * v < M * total f xs := by
  induction xs with
  | nil => exact False.elim (ne rfl)
  | cons x xs ih =>
    have hx := h x (List.Mem.head _)
    have rest : xs.length * v ≤ M * total f xs := by
      by_cases e : xs = []
      · simp [e,total]
      · exact Nat.le_of_lt (ih (fun y hy => h y (List.Mem.tail _ hy)) e)
    simp only [List.length_cons,Nat.succ_mul,total,Nat.mul_add]
    omega

-- A pure strategy is any object whose payoff row is bounded by its
-- all-negative word. A list of strategies permits arbitrary rational mixing.
theorem minimaxUpper {A P W : Type} (n : Nat) (w : A → Nat) (f : A → Nat → Nat)
    (early : ∀ x t, f x (t+1) ≤ f x t) (xs : List A)
    (word : P → List Nat) (cycle : List Nat) (valid : ∀ p, order (word p) = cycle)
    (pay : P → W → Nat) (worlds : List W) (ne : worlds ≠ [])
    (reduce : ∀ p, total (pay p) worlds ≤
      value (fun j t => reward n w f j t xs) 1 (word p))
    (mix : List P) :
    ∃ u, u ∈ worlds ∧ worlds.length * total (fun p => pay p u) mix ≤
       mix.length * value (fun j t => reward n w f j t xs) 1 cycle := by
  let v := value (fun j t => reward n w f j t xs) 1 cycle
  have h := cap (fun p => total (pay p) worlds) mix v
    (fun p => Nat.le_trans (reduce p) (joint n w f early xs (word p) cycle (valid p)))
  rw [transpose pay mix worlds] at h
  apply Classical.byContradiction
  intro no
  have q := tooLarge (fun u => total (fun p => pay p u) mix) worlds worlds.length
    (mix.length * v) (fun u hu => Nat.lt_of_not_ge (fun hh => no ⟨u,hu,hh⟩)) ne
  exact Nat.lt_irrefl _ (Nat.lt_of_lt_of_le q (Nat.mul_le_mul_left worlds.length h))

-- D_r with L-1 represented directly as slot, and U_1-1 as before.
def time (m before slot u : Nat) := u + (m-1)*before + slot

theorem sharpTime (m n k r before slot u : Nat)
    (h1 : before ≤ n-k) (h2 : slot ≤ m-1) (h3 : u ≤ n-k+r) :
    time m before slot u ≤ time m (n-k) (m-1) (n-k+r) := by
  have h := Nat.mul_le_mul_left (m-1) h1
  unfold time
  omega

theorem threshold (m n k r : Nat) (pos : 1 ≤ m) :
    time m (n-k) (m-1) (n-k+r) = m*(n-k)+r+(m-1) := by
  have h : (m-1+1)*(n-k) = m*(n-k) := by rw [Nat.sub_add_cancel pos]
  rw [Nat.succ_mul] at h
  unfold time
  omega
end Discovery

namespace Discovery
-- Action u relabels the worlds. The enumerator acts transitively with
-- equal multiplicity, expressed by a permutation of the payoff column.
theorem equalSum (x y : List Nat) (h : List.Perm x y) :
    total id x = total id y := by
  induction h with
  | nil => rfl
  | cons a h ih => simp only [total,ih]
  | swap a b l => simp only [total]; omega
  | trans _ _ i j => exact Eq.trans i j

theorem mapTotal {X : Type} (p : X → Nat) (l : List X) :
    total id (l.map p) = total p l := by
  induction l with
  | nil => rfl
  | cons x xs ih => simp only [List.map_cons,total,id_eq,ih]

theorem attain {W : Type} (pay : W → Nat) (worlds : List W)
    (relabel : W → W → W)
    (uniform : ∀ u, List.Perm (worlds.map (fun z => pay (relabel z u))) (worlds.map pay))
    (u : W) :
    total (fun z => pay (relabel z u)) worlds = total pay worlds := by
  have a := equalSum _ _ (uniform u)
  rw [mapTotal,mapTotal] at a
  exact a
end Discovery

namespace Discovery
-- An exhaustive catalogue. In slot j each possible gap vector that fits
-- contributes one world. Entries carry their actual vector of hit times.
variable {X W G : Type}
structure Entry (W X : Type) where
  world : W
  gaps : X
  first : Nat
  actual : List Nat

def grow (n : Nat) (w : X → Nat) (j t : Nat)
    (lab : Nat → X → W) (tm : Nat → X → List Nat) (tail : List (Entry W X)) :
    List X → List (Entry W X)
  | [] => tail
  | x :: l => if j + w x ≤ n then
      Entry.mk (lab t x) x t (tm t x) :: grow n w j t lab tm tail l
    else grow n w j t lab tm tail l

def catalogue (n : Nat) (w : X → Nat) (xs : List X)
    (lab : Nat → X → W) (tm : Nat → X → List Nat)
    (t : Nat) : List Nat → List (Entry W X)
  | [] => []
  | j :: js => grow n w j t lab tm (catalogue n w xs lab tm (t+1) js) xs

theorem composeTotal {Y : Type} (p : Y → Nat) (g : X → Y) (a : List X) :
    total p (a.map g) = total (fun x => p (g x)) a := by
  induction a with
  | nil => rfl
  | cons x l ih => simp only [List.map_cons,total,ih]

theorem permTotal (p : X → Nat) (a b : List X) (h : List.Perm a b) :
    total p a = total p b := by
  induction h with
  | nil => rfl
  | cons x _ ih => simp only [total,ih]
  | swap x y l => simp only [total]; omega
  | trans _ _ i j => exact Eq.trans i j

theorem slotSum (n : Nat) (w : X → Nat) (xs : List X)
    (lab : Nat → X → W) (tm : Nat → X → List Nat)
    (u : List Nat → Nat) (j t : Nat) (tail : List (Entry W X)) :
    total (fun e => u e.actual) (grow n w j t lab tm tail xs) =
    reward n w (fun x s => u (tm s x)) j t xs + total (fun e => u e.actual) tail := by
  induction xs with
  | nil => simp [grow,reward]
  | cons x l ih =>
    by_cases h : j + w x ≤ n
    · simp only [grow,if_pos h,total,ih,reward,Nat.add_assoc]
    · simp [grow,h,reward,ih]

theorem book (n : Nat) (w : X → Nat) (xs : List X)
    (lab : Nat → X → W) (tm : Nat → X → List Nat)
    (u : List Nat → Nat) (t : Nat) (l : List Nat) :
    total (fun (e : Entry W X) => u e.actual) (catalogue n w xs lab tm t l) =
    value (fun j s => reward n w (fun x z => u (tm z x)) j s xs) t l := by
  induction l generalizing t with
  | nil => rfl
  | cons j js ih =>
    rw [catalogue,slotSum,ih,value]

-- Each world has its correct payoff on its own entry.
theorem readBook (pay : W → Nat) (u : List Nat → Nat)
    (l : List (Entry W X)) (ok : ∀ e, e ∈ l → pay e.world = u e.actual) :
    total pay (l.map Entry.world) = total (fun e => u e.actual) l := by
  induction l with
  | nil => rfl
  | cons e l ih =>
    have he := ok e (List.Mem.head _)
    have ht := ih (fun y hy => ok y (List.Mem.tail _ hy))
    simp only [List.map_cons,total,he,ht]

theorem rewardLe (n : Nat) (w : X → Nat) (f g : X → Nat → Nat) (h : ∀ x t, f x t ≤ g x t)
    (j t : Nat) (xs : List X) : reward n w f j t xs ≤ reward n w g j t xs := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons x l ih =>
    have hx := h x t
    by_cases he : j + w x ≤ n
    · simp only [reward,if_pos he]; omega
    · simp only [reward,if_neg he]; omega

theorem valueLe (R S : Nat → Nat → Nat) (h : ∀ j t, R j t ≤ S j t)
    (t : Nat) (l : List Nat) : value R t l ≤ value S t l := by
  induction l generalizing t with
  | nil => exact Nat.le_refl _
  | cons j js ih => exact Nat.add_le_add (h j t) (ih (t+1))

-- A representation of a complete search transcript for each placement.
structure Transcript (W X : Type) (n : Nat) (w : X → Nat) (xs : List X)
    (worlds : List W) (cycle : List Nat) (ideal : Nat → X → List Nat) where
  seq : List Nat
  label : Nat → X → W
  times : Nat → X → List Nat
  outcome : W → List Nat
  slots : order seq = cycle
  enumeration : List.Perm ((catalogue n w xs label times 1 seq).map Entry.world) worlds
  consistent : ∀ e, e ∈ catalogue n w xs label times 1 seq → outcome e.world = e.actual
  delays : ∀ t x (i : Nat), (ideal t x)[i]? = none ∨
    ∃ a b : Nat, (ideal t x)[i]? = some a ∧ (times t x)[i]? = some b ∧ a ≤ b

def Earlier (u : List Nat → Nat) := ∀ a b : List Nat,
    (∀ i : Nat, a[i]? = none ∨ ∃ x y : Nat, a[i]? = some x ∧ b[i]? = some y ∧ x ≤ y) →
    u b ≤ u a

theorem certifiedUpper (n : Nat) (w : X → Nat) (xs : List X) (worlds : List W)
    (cycle : List Nat) (ideal : Nat → X → List Nat)
    (u : List Nat → Nat) (mono : Earlier u)
    (early : ∀ x t, u (ideal (t+1) x) ≤ u (ideal t x)) (ne : worlds ≠ [])
    (mix : List (Transcript W X n w xs worlds cycle ideal)) :
    ∃ v, v ∈ worlds ∧ worlds.length * total (fun p => u (p.outcome v)) mix ≤
      mix.length * value (fun j t => reward n w (fun x s => u (ideal s x)) j t xs) 1 cycle := by
  apply minimaxUpper n w (fun x s => u (ideal s x)) early xs
    (fun (p : Transcript W X n w xs worlds cycle ideal) => p.seq) cycle (fun p => p.slots) (fun p v => u (p.outcome v)) worlds ne _ mix
  intro p
  rw [← permTotal (fun v => u (p.outcome v)) _ _ p.enumeration]
  rw [readBook (fun v => u (p.outcome v)) u _ (fun e he => congrArg u (p.consistent e he))]
  rw [book]
  exact valueLe _ _ (fun j t => rewardLe n w (fun x s => u (p.times s x))
    (fun x s => u (ideal s x)) (fun x s => mono _ _ (p.delays s x)) j t xs) 1 p.seq

-- For a transitive action, all expected payoffs are equal. No payoff
-- permutation hypothesis or uniform-column probability is supplied.
theorem symmetricLower (worlds : List W) (actions : List G)
    (act : G → W → W) (pay : W → Nat)
    (bij : ∀ g, List.Perm (worlds.map (act g)) worlds)
    (trans : ∀ v z, ∃ h : G → G, List.Perm (actions.map h) actions ∧
      ∀ g, act g v = act (h g) z) (v : W) :
    worlds.length * total (fun g => pay (act g v)) actions =
    actions.length * total pay worlds := by
  have same : ∀ z, total (fun g => pay (act g v)) actions =
      total (fun g => pay (act g z)) actions := by
    intro z
    obtain ⟨h,hp,he⟩ := trans v z
    have eq := permTotal (fun g => pay (act g z)) _ _ hp
    rw [composeTotal] at eq
    simpa only [he] using eq
  have con : ∀ (Y : Type) (l : List Y) (f : Y → Nat) (a : Nat),
      (∀ y, f y = a) → total f l = l.length * a := by
    intro Y l f a h
    induction l with
    | nil => simp [total]
    | cons x l ih =>
      rw [total,h x,ih,List.length_cons,Nat.succ_mul,Nat.add_comm]
  have eq := transpose (fun z g => pay (act g z)) worlds actions
  rw [con W worlds _ _ (fun z => (same z).symm)] at eq
  rw [eq]
  apply con
  intro g
  rw [← composeTotal pay (act g) worlds]
  exact permTotal pay _ _ (bij g)
end Discovery

namespace Discovery
-- Certified value, expressed without division. Opponents submit transcript
-- tables. The proposed policy uses a cyclic table and a transitive relabeling.
theorem gameValue {W X G : Type} (n : Nat) (w : X → Nat) (xs : List X)
    (worlds : List W) (cycle : List Nat) (ideal : Nat → X → List Nat)
    (u : List Nat → Nat) (mono : Earlier u)
    (early : ∀ x t, u (ideal (t+1) x) ≤ u (ideal t x))
    (ne : worlds ≠ []) (actions : List G) (act : G → W → W)
    (bij : ∀ g, List.Perm (worlds.map (act g)) worlds)
    (trans : ∀ v z, ∃ h : G → G, List.Perm (actions.map h) actions ∧
      ∀ g, act g v = act (h g) z)
    (label : Nat → X → W) (outcome : W → List Nat)
    (enum : List.Perm ((catalogue n w xs label ideal 1 cycle).map Entry.world) worlds)
    (correct : ∀ e, e ∈ catalogue n w xs label ideal 1 cycle → outcome e.world = e.actual) :
    let V := value (fun j t => reward n w (fun x s => u (ideal s x)) j t xs) 1 cycle
    (∀ mix : List (Transcript W X n w xs worlds cycle ideal),
      ∃ v, v ∈ worlds ∧ worlds.length * total (fun p => u (p.outcome v)) mix ≤
        mix.length * V) ∧
    (∀ v, worlds.length * total (fun g => u (outcome (act g v))) actions =
      actions.length * V) := by
  constructor
  · exact certifiedUpper n w xs worlds cycle ideal u mono early ne
  · intro v
    have a := symmetricLower worlds actions act (fun z => u (outcome z)) bij trans v
    have b : total (fun z => u (outcome z)) worlds =
        value (fun j t => reward n w (fun x s => u (ideal s x)) j t xs) 1 cycle := by
      rw [← permTotal (fun z => u (outcome z)) _ _ enum]
      rw [readBook (fun z => u (outcome z)) u _ (fun e he => congrArg u (correct e he))]
      rw [book]
    rw [b] at a
    exact a
#check gameValue
end Discovery
