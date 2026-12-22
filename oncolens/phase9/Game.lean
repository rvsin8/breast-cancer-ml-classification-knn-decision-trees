prelude
import Init.Omega
import Init.Data.List.Basic
namespace Boundary

def bin : Nat → Nat → Nat
 | _, 0 => 1
 | 0, _+1 => 0
 | n+1, k+1 => bin n k + bin n (k+1)

theorem pos (n k : Nat) (h : k ≤ n) : 0 < bin n k := by
  induction n generalizing k with
  | zero =>
    have e : k = 0 := by omega
    subst k
    exact Nat.zero_lt_succ _
  | succ n ih =>
    cases k with
    | zero => exact Nat.zero_lt_succ _
    | succ k =>
      rw [bin]
      have q := ih k (by omega)
      omega

theorem strict (k n m : Nat) (h : 0 < k) (a : k ≤ n) (b : n < m) :
    bin n k < bin m k := by
  cases k with
  | zero => omega
  | succ k =>
    induction m with
    | zero => omega
    | succ m ih =>
      have p := pos m k (by omega)
      rw [bin]
      by_cases e : n = m
      · subst n; omega
      · have t := ih (by omega)
        omega

def sum (f : Nat → Nat) : List Nat → Nat
 | [] => 0
 | n::l => f n + sum f l

theorem scale (f : Nat → Nat) (l : List Nat) (c : Nat) :
    sum (fun n => f n * c) l = sum f l * c := by
  induction l with
  | nil => simp [sum]
  | cons n l ih => rw [sum,sum,ih,Nat.add_mul]

theorem bound (f g : Nat → Nat) (l : List Nat) (h : ∀ n, n ∈ l → f n ≤ g n) :
    sum f l ≤ sum g l := by
  induction l with
  | nil => exact Nat.le_refl _
  | cons n l ih =>
    exact Nat.add_le_add (h n (.head _)) (ih (fun i hi => h i (.tail _ hi)))

theorem force (f g : Nat → Nat) (l : List Nat) (h : ∀ n, n ∈ l → f n ≤ g n)
    (cap : sum g l ≤ sum f l) : ∀ n, n ∈ l → f n = g n := by
  induction l with
  | nil => intro n hn; cases hn
  | cons n l ih =>
    have r : ∀ i, i ∈ l → f i ≤ g i := fun i hi => h i (.tail _ hi)
    have a := bound f g l r
    have b := h n (.head _)
    rw [sum,sum] at cap
    intro i hi
    cases hi with
    | head => omega
    | tail _ hi => exact ih r (by omega) i hi

-- Store K-1 as k and each feasible group size minus one as n.
def size (n : Nat) := n+1
def weight (k n : Nat) := size n * bin n k

def fits (l : List Nat) (k a b T : Nat) :=
  ∃ p : Nat → Nat, sum p l ≤ T ∧
    ∀ n, n ∈ l → size n * a ≤ p n ∧ weight k n * b ≤ p n

def need (k a b n : Nat) := max (size n * a) (weight k n * b)

theorem frontier (l : List Nat) (k a b T : Nat) :
    fits l k a b T ↔ sum (need k a b) l ≤ T := by
  constructor
  · intro hf
    obtain ⟨p,hp,h⟩ := hf
    apply Nat.le_trans (bound _ p l _) hp
    intro n hn
    have t := h n hn
    unfold need
    omega
  · intro h
    refine ⟨need k a b,h,?_⟩
    intro n hn
    unfold need
    omega

theorem sizesPositive (l : List Nat) (ne : l ≠ []) : 0 < sum size l := by
  cases l with
  | nil => exact False.elim (ne rfl)
  | cons n l => rw [sum,size]; omega

def equalSize (l : List Nat) := ∀ i, i ∈ l → ∀ j, j ∈ l → i = j

theorem proportional (l : List Nat) (k d : Nat)
    (hd : ∀ i, i ∈ l → bin i k = d) :
    sum (weight k) l = sum size l * d := by
  induction l with
  | nil => simp [sum]
  | cons n l ih =>
    rw [sum,sum,weight,hd n (.head _),ih (fun i hi => hd i (.tail _ hi)),Nat.add_mul]

theorem classification (l : List Nat) (k : Nat) (ne : l ≠ [])
    (feasible : ∀ i, i ∈ l → k ≤ i) :
    fits l k (sum (weight k) l) (sum size l) (sum size l * sum (weight k) l) ↔
    k = 0 ∨ equalSize l := by
  have hn := sizesPositive l ne
  constructor
  · intro hf
    obtain ⟨p,hp,req⟩ := hf
    have x := force (fun n => size n * sum (weight k) l) p l
      (fun i hi => (req i hi).1) (by rw [scale]; exact hp)
    have y := force (fun n => weight k n * sum size l) p l
      (fun i hi => (req i hi).2) (by rw [scale,Nat.mul_comm (sum (weight k) l)]; exact hp)
    have ratio : ∀ i, i ∈ l → sum (weight k) l = bin i k * sum size l := by
      intro i hi
      have eq := (x i hi).trans (y i hi).symm
      change size i * sum (weight k) l = (size i * bin i k) * sum size l at eq
      rw [Nat.mul_assoc] at eq
      exact Nat.eq_of_mul_eq_mul_left (Nat.zero_lt_succ i) eq
    by_cases ek : k = 0
    · exact Or.inl ek
    right
    intro i hi j hj
    have eq := Nat.eq_of_mul_eq_mul_right hn ((ratio i hi).symm.trans (ratio j hj))
    by_cases lt : i < j
    · have z := strict k i j (by omega) (feasible i hi) lt
      omega
    by_cases gt : j < i
    · have z := strict k j i (by omega) (feasible j hj) gt
      omega
    omega
  · intro alt
    have c : ∃ d, ∀ i, i ∈ l → bin i k = d := by
      cases alt with
      | inl e => subst k; exact ⟨1,fun i _ => by cases i <;> rfl⟩
      | inr eq =>
        cases l with
        | nil => exact False.elim (ne rfl)
        | cons n l =>
          exact ⟨bin n k,fun i hi => congrArg (fun j => bin j k) (eq i hi n (.head _))⟩
    obtain ⟨d,hd⟩ := c
    refine ⟨fun i => size i * sum (weight k) l,?_,?_⟩
    · rw [scale]; exact Nat.le_refl _
    · intro i hi
      constructor
      · exact Nat.le_refl _
      · rw [weight,hd i hi,proportional l k d hd,Nat.mul_assoc,Nat.mul_comm d]
        exact Nat.le_refl _
end Boundary

namespace Boundary
theorem incidence (n k : Nat) : (k+1) * bin (n+1) (k+1) = (n+1) * bin n k := by
  induction n generalizing k with
  | zero =>
    cases k with
    | zero => rfl
    | succ k => simp [bin]
  | succ n ih =>
    cases k with
    | zero =>
      have q := ih 0
      simp only [bin] at q ⊢
      omega
    | succ k =>
      have a := ih k
      have b := ih (k+1)
      rw [show bin (n+1+1) (k+1+1) =
        bin (n+1) (k+1) + bin (n+1) (k+1+1) from by rw [bin]]
      rw [Nat.mul_add,b,Nat.succ_mul (k+1),a,Nat.succ_mul (n+1)]
      have c := Nat.mul_add (n+1) (bin n k) (bin n (k+1))
      have d : bin (n+1) (k+1) = bin n k + bin n (k+1) := by rw [bin]
      rw [d]
      omega

-- Average success counts over the placements in each group.
def counts (l : List Nat) (k a b T : Nat) :=
  ∃ p : Nat → Nat, sum p l ≤ T ∧ ∀ n, n ∈ l →
    bin (n+1) (k+1) * ((k+1)*a) ≤ bin n k * p n ∧
    bin (n+1) (k+1) * ((k+1)*b) ≤ p n

theorem convert (n k a : Nat) : bin (n+1) (k+1) * ((k+1)*a) = weight k n * a := by
  rw [← Nat.mul_assoc,Nat.mul_comm _ (k+1),incidence]
  rfl

theorem countFrontier (l : List Nat) (k a b T : Nat) (ok : ∀ i, i ∈ l → k ≤ i) :
    counts l k a b T ↔ sum (need k a b) l ≤ T := by
  rw [← frontier]
  have equivalence : ∀ i, i ∈ l → ∀ p : Nat,
      bin (i+1) (k+1) * ((k+1)*a) ≤ bin i k * p ↔ size i * a ≤ p := by
    intro i hi p
    rw [convert,weight,Nat.mul_comm (size i),Nat.mul_assoc]
    constructor
    · exact fun e => Nat.le_of_mul_le_mul_left e (pos i k (ok i hi))
    · exact fun e => Nat.mul_le_mul_left _ e
  constructor
  · intro e
    obtain ⟨p,h,g⟩ := e
    refine ⟨p,h,fun i hi => ⟨(equivalence i hi _).mp (g i hi).1,?_⟩⟩
    rw [← convert]
    exact (g i hi).2
  · intro e
    obtain ⟨p,h,g⟩ := e
    refine ⟨p,h,fun i hi => ⟨(equivalence i hi _).mpr (g i hi).1,?_⟩⟩
    rw [convert]
    exact (g i hi).2
end Boundary

namespace Boundary
-- The two separate optima in integer units.
theorem endpoints (l : List Nat) (k : Nat) (ne : l ≠ [])
    (feasible : ∀ i, i ∈ l → k ≤ i) :
    counts l k (sum (weight k) l) (sum size l) (sum size l * sum (weight k) l) ↔
    k = 0 ∨ equalSize l := by
  rw [countFrontier l k _ _ _ feasible,← frontier,classification l k ne feasible]
end Boundary
namespace Regular
variable {A W : Type}
def sum {X : Type} (f : X → Nat) : List X → Nat
 | [] => 0
 | x::l => f x + sum f l

theorem add {X : Type} (f g : X → Nat) (l : List X) :
    sum (fun i => f i + g i) l = sum f l + sum g l := by
  induction l with
  | nil => rfl
  | cons x l ih => simp only [sum,ih]; omega

theorem constant {X : Type} (l : List X) (f : X → Nat) (c : Nat)
    (h : ∀ i, i ∈ l → f i = c) : sum f l = l.length * c := by
  induction l with
  | nil => simp [sum]
  | cons x l ih =>
    rw [sum,h x (.head _),ih (fun i hi => h i (.tail _ hi)),List.length_cons,Nat.succ_mul,Nat.add_comm]

theorem mono {X : Type} (l : List X) (f g : X → Nat)
    (h : ∀ i, i ∈ l → f i ≤ g i) : sum f l ≤ sum g l := by
  induction l with
  | nil => exact Nat.le_refl _
  | cons x l ih => exact Nat.add_le_add (h x (.head _)) (ih (fun i hi => h i (.tail _ hi)))

theorem transpose (l : List A) (ws : List W) (s : A → W → Nat) :
    sum (fun w => sum (fun a => s a w) l) ws = sum (fun a => sum (s a) ws) l := by
  induction l with
  | nil =>
    have z := constant ws (fun _ => 0) 0 (fun _ _ => rfl)
    simpa [sum] using z
  | cons x l ih =>
    simp only [sum]
    rw [add (s x) (fun w => sum (fun a => s a w) l),ih]

theorem necessary (l : List A) (ws : List W) (s : A → W → Nat) (d c : Nat)
    (col : ∀ a, a ∈ l → sum (s a) ws ≤ d)
    (row : ∀ w, w ∈ ws → c ≤ sum (fun a => s a w) l) :
    ws.length * c ≤ l.length * d := by
  have e := mono ws (fun _ => c) (fun w => sum (fun a => s a w) l) row
  rw [constant ws _ c (fun _ _ => rfl),transpose] at e
  have b := mono l (fun a => sum (s a) ws) (fun _ => d) col
  rw [constant l (fun _ => d) d (fun _ _ => rfl)] at b
  exact Nat.le_trans e b

-- All designated first queries of all placements, one ticket per incidence.
def ticket (M : W → A → Nat) (s : W → A → Nat) (vs : List A) (ws : List W) :=
  sum (fun z => sum (fun i => M z i * s z i) vs) ws

theorem mulSum {X : Type} (xs : List X) (f : X → Nat) (b : Nat) :
    sum (fun x => f x * b) xs = sum f xs * b := by
  induction xs with
  | nil => simp [sum]
  | cons x xs ih => rw [sum,sum,ih,Nat.add_mul]

theorem ticketMass (M : W → A → Nat) (vs : List A) (ws : List W) (k : Nat)
    (card : ∀ w, w ∈ ws → sum (M w) vs = k) :
    ticket M (fun _ _ => 1) vs ws = ws.length * k := by
  unfold ticket
  simp only [Nat.mul_one]
  exact constant ws _ k card

theorem first (M : W → A → Nat) (vs : List A) (ws : List W) (k d : Nat)
    (card : ∀ w, w ∈ ws → sum (M w) vs = k)
    (deg : ∀ i, i ∈ vs → sum (fun z => M z i) ws = d)
    (w : W) (hw : w ∈ ws) :
    ticket M (fun _ i => M w i) vs ws = k*d := by
  unfold ticket
  rw [transpose vs ws (fun i z => M z i * M w i)]
  have eq : sum (fun i => sum (fun z => M z i * M w i) ws) vs =
      sum (fun i => M w i * d) vs := by
    have e : ∀ i, i ∈ vs → sum (fun z => M z i * M w i) ws = M w i * d := by
      intro i hi
      rw [mulSum,deg i hi,Nat.mul_comm]
    exact Nat.le_antisymm (mono vs _ _ (fun i hi => Nat.le_of_eq (e i hi)))
      (mono vs _ _ (fun i hi => Nat.le_of_eq (e i hi).symm))
  rw [eq,mulSum,card w hw]

theorem finish (M : W → A → Nat) (vs : List A) (ws : List W) (k : Nat)
    (card : ∀ w, w ∈ ws → sum (M w) vs = k)
    (win : W → Nat) (unique : sum win ws = 1) :
    ticket M (fun z _ => win z) vs ws = k := by
  unfold ticket
  have e : ∀ z, z ∈ ws → sum (fun i => M z i * win z) vs = win z * k := by
    intro z hz
    rw [mulSum,card z hz,Nat.mul_comm]
  have eq : sum (fun z => sum (fun i => M z i * win z) vs) ws = sum (fun z => win z * k) ws :=
    Nat.le_antisymm (mono ws _ _ (fun z hz => Nat.le_of_eq (e z hz)))
      (mono ws _ _ (fun z hz => Nat.le_of_eq (e z hz).symm))
  rw [eq,mulSum,unique,Nat.one_mul]
end Regular
namespace Regular
open Boundary
variable {W A : Type}

-- One group. The data describe a regular finite search game.
-- Each action has two payoffs. Averaging is over a list of fixed placements.
structure Block (W A : Type) (n k : Nat) where
  ws : List W
  sizeW : ws.length = bin (n+1) (k+1)
  hit : A → W → Nat
  done : A → W → Nat
  colH : ∀ a, sum (hit a) ws ≤ bin n k
  colD : ∀ a, sum (done a) ws ≤ 1
  tickets : List A
  len : tickets.length = bin (n+1) (k+1) * (k+1)
  rowH : ∀ w, w ∈ ws → sum (fun a => hit a w) tickets = (k+1) * bin n k
  rowD : ∀ w, w ∈ ws → sum (fun a => done a w) tickets = k+1

def localMix {n k : Nat} (B : Block W A n k) (p a b : Nat) :=
  ∃ l : List A, 0 < l.length ∧ ∀ w, w ∈ B.ws →
    (k+1)*a*l.length ≤ sum (fun x => B.hit x w) l * p ∧
    (k+1)*b*l.length ≤ sum (fun x => B.done x w) l * p

theorem avg (ws : List W) (l : List A) (s : A → W → Nat) (c d p : Nat)
    (len : 0 < l.length) (col : ∀ x, sum (s x) ws ≤ d)
    (row : ∀ w, w ∈ ws → c*l.length ≤ sum (fun x => s x w) l * p) :
    ws.length*c ≤ d*p := by
  have q := necessary l ws (fun x w => s x w * p) (d*p) (c*l.length)
    (fun x _ => by rw [mulSum]; exact Nat.mul_le_mul_right p (col x))
    (fun w hw => by rw [mulSum]; exact row w hw)
  rw [← Nat.mul_assoc, Nat.mul_comm l.length] at q
  exact Nat.le_of_mul_le_mul_right q len

theorem blockLaw {n k : Nat} (B : Block W A n k) (ok : k ≤ n) (p a b : Nat) :
    localMix B p a b ↔
      bin (n+1) (k+1) * ((k+1)*a) ≤ bin n k * p ∧
      bin (n+1) (k+1) * ((k+1)*b) ≤ p := by
  constructor
  · intro e
    obtain ⟨l,len,h⟩ := e
    have x := avg B.ws l B.hit _ _ p len B.colH (fun w hw => (h w hw).1)
    have y := avg B.ws l B.done _ _ p len B.colD (fun w hw => (h w hw).2)
    rw [B.sizeW] at x
    rw [B.sizeW,Nat.one_mul] at y
    exact ⟨x,y⟩
  · intro h
    refine ⟨B.tickets,?_,?_⟩
    · rw [B.len]
      exact Nat.mul_pos (pos _ _ (by omega)) (Nat.zero_lt_succ _)
    · intro w hw
      rw [B.rowH w hw,B.rowD w hw,B.len]
      have move : ∀ t : Nat, (k+1)*t*(bin (n+1) (k+1)*(k+1)) =
          (k+1)*(bin (n+1) (k+1)*((k+1)*t)) := by
        intro t
        rw [Nat.mul_comm ((k+1)*t),Nat.mul_comm (bin (n+1) (k+1)) (k+1),Nat.mul_assoc]
      rw [move a,move b,Nat.mul_assoc (k+1) (bin n k)]
      exact ⟨Nat.mul_le_mul_left _ h.1,Nat.mul_le_mul_left _ h.2⟩

def simultaneous (l : List Nat) (k a b T : Nat) (games : ∀ n, n ∈ l → Block W A n k) :=
  ∃ p : Nat → Nat, Boundary.sum p l ≤ T ∧ ∀ n, ∀ hn : n ∈ l, localMix (games n hn) (p n) a b

theorem equivalence (l : List Nat) (k a b T : Nat) (ok : ∀ i, i ∈ l → k ≤ i)
    (games : ∀ n, n ∈ l → Block W A n k) :
    simultaneous l k a b T games ↔ counts l k a b T := by
  constructor
  · intro e
    obtain ⟨p,h,v⟩ := e
    exact ⟨p,h,fun i hi => (blockLaw (games i hi) (ok i hi) _ _ _).mp (v i hi)⟩
  · intro e
    obtain ⟨p,h,v⟩ := e
    exact ⟨p,h,fun i hi => (blockLaw (games i hi) (ok i hi) _ _ _).mpr (v i hi)⟩

theorem sharp (l : List Nat) (k a b T : Nat) (ok : ∀ i, i ∈ l → k ≤ i)
    (games : ∀ n, n ∈ l → Block W A n k) :
    simultaneous l k a b T games ↔ Boundary.sum (need k a b) l ≤ T :=
  (equivalence l k a b T ok games).trans (countFrontier l k a b T ok)

theorem incompatible (l : List Nat) (k : Nat) (ne : l ≠ [])
    (ok : ∀ i, i ∈ l → k ≤ i) (games : ∀ n, n ∈ l → Block W A n k) :
    simultaneous l k (Boundary.sum (weight k) l) (Boundary.sum size l)
      (Boundary.sum size l * Boundary.sum (weight k) l) games ↔ k = 0 ∨ equalSize l :=
  (equivalence _ _ _ _ _ ok games).trans (endpoints l k ne ok)
#check sharp
#check incompatible
end Regular

namespace Regular
variable {W I : Type}
def copies {X : Type} (x : X) : Nat → List X
 | 0 => []
 | n+1 => x::copies x n

theorem copied {X : Type} (f : X → Nat) (x : X) (n : Nat) :
    sum f (copies x n) = n*f x := by
  induction n with
  | zero => simp [copies,sum]
  | succ n ih => rw [copies,sum,ih,Nat.succ_mul,Nat.add_comm]

def join {X : Type} : List X → List X → List X
 | [], y => y
 | i::x, y => i :: join x y

theorem cat {X : Type} (f : X → Nat) (x y : List X) :
    sum f (join x y) = sum f x + sum f y := by
  induction x with
  | nil => simp [sum,join]
  | cons i x ih => rw [join,sum,sum,ih,Nat.add_assoc]

def starts (M : W → I → Nat) (w : W) : List I → List (W × I)
 | [] => []
 | i::l => join (copies (w,i) (M w i)) (starts M w l)

def deals (M : W → I → Nat) (l : List I) : List W → List (W × I)
 | [] => []
 | w::ws => join (starts M w l) (deals M l ws)

theorem onStarts (M : W → I → Nat) (f : W × I → Nat) (w : W) (l : List I) :
    sum f (starts M w l) = sum (fun i => M w i * f (w,i)) l := by
  induction l with
  | nil => rfl
  | cons i l ih => rw [starts,cat,copied,ih,sum]

theorem onDeals (M : W → I → Nat) (f : W × I → Nat) (l : List I) (ws : List W) :
    sum f (deals M l ws) = ticket M (fun z i => f (z,i)) l ws := by
  unfold ticket
  induction ws with
  | nil => rfl
  | cons w ws ih => rw [deals,cat,onStarts,ih,sum]

-- Regular incidence data. Indices outside vs and ws are allowed as
-- relaxed actions with no greater column payoffs.
structure Design (W I : Type) (n k : Nat) where
  vs : List I
  ws : List W
  M : W → I → Nat
  matchW : W → W → Nat
  sizeW : ws.length = Boundary.bin (n+1) (k+1)
  card : ∀ w, w ∈ ws → sum (M w) vs = k+1
  degree : ∀ i, i ∈ vs → sum (fun z => M z i) ws = Boundary.bin n k
  limit : ∀ i, sum (fun z => M z i) ws ≤ Boundary.bin n k
  unique : ∀ w, w ∈ ws → sum (fun z => matchW z w) ws = 1
  atMost : ∀ z, sum (matchW z) ws ≤ 1

def make {n k : Nat} (D : Design W I n k) : Block W (W × I) n k where
  ws := D.ws
  sizeW := D.sizeW
  hit := fun x w => D.M w x.2
  done := fun x w => D.matchW x.1 w
  colH := fun x => D.limit x.2
  colD := fun x => D.atMost x.1
  tickets := deals D.M D.vs D.ws
  len := by
    have e := onDeals D.M (fun _ => 1) D.vs D.ws
    rw [constant _ _ 1 (fun _ _ => rfl),Nat.mul_one,ticketMass D.M D.vs D.ws (k+1) D.card,D.sizeW] at e
    exact e
  rowH := by
    intro w hw
    rw [onDeals]
    exact first D.M D.vs D.ws (k+1) _ D.card D.degree w hw
  rowD := by
    intro w hw
    rw [onDeals]
    exact finish D.M D.vs D.ws (k+1) D.card (fun z => D.matchW z w) (D.unique w hw)

theorem designLaw (l : List Nat) (k : Nat) (ne : l ≠ [])
    (ok : ∀ i, i ∈ l → k ≤ i) (d : ∀ n, n ∈ l → Design W I n k) :
    simultaneous l k (Boundary.sum (Boundary.weight k) l) (Boundary.sum Boundary.size l)
      (Boundary.sum Boundary.size l * Boundary.sum (Boundary.weight k) l)
      (fun n h => make (d n h)) ↔ k = 0 ∨ Boundary.equalSize l :=
  incompatible l k ne ok _
#check designLaw
end Regular
