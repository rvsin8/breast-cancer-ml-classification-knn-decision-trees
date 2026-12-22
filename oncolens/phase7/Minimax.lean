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

def win (label : W → I → Bool) (S : W → Prop) (free : I → Prop)
    (r b : Nat) : Prop :=
  ∃ p, Legal free b p ∧ ∀ w, S w → r ≤ hits label w p

-- Recursive test without quantification over strategies.
def feasible (label : W → I → Bool) (S : W → Prop) (free : I → Prop)
    (r : Nat) : Nat → Prop
  | 0 => ∀ w, S w → r = 0
  | b+1 => (∀ w, S w → r = 0) ∨ ∃ i, free i ∧
      feasible label (fun w => S w ∧ label w i = false)
        (fun j => free j ∧ j ≠ i) r b ∧
      feasible label (fun w => S w ∧ label w i = true)
        (fun j => free j ∧ j ≠ i) (r-1) b

theorem exactBudget (label : W → I → Bool) (S : W → Prop) (free : I → Prop)
    (r b : Nat) : feasible label S free r b ↔ win label S free r b := by
  induction b generalizing S free r with
  | zero =>
    constructor
    · intro z
      rw [feasible] at z
      refine ⟨.stop, ?_, ?_⟩
      · simp [Legal]
      · intro w hw
        rw [z w hw]
        exact Nat.zero_le _
    · intro e
      obtain ⟨p,l,h⟩ := e
      cases p with
      | stop =>
        rw [feasible]
        intro w hw
        have q := h w hw
        simp [hits] at q
        exact q
      | ask i u v => simp [Legal] at l
  | succ b ih =>
    rw [feasible]
    constructor
    · intro e
      rcases e with z | ⟨i,fi,lo,hi⟩
      · refine ⟨.stop, ?_, ?_⟩
        · simp [Legal]
        · intro w hw
          rw [z w hw]
          exact Nat.zero_le _
      · obtain ⟨l,ll,lh⟩ := (ih _ _ _).mp lo
        obtain ⟨h,hl,hh⟩ := (ih _ _ _).mp hi
        refine ⟨.ask i l h, ?_, ?_⟩
        · rw [Legal]
          exact ⟨fi,ll,hl⟩
        · intro w hw
          cases t : label w i with
          | false =>
            have u := lh w ⟨hw,t⟩
            simpa [hits,t] using u
          | true =>
            have u := hh w ⟨hw,t⟩
            simp [hits,t]
            omega
    · intro e
      obtain ⟨p,l,h⟩ := e
      cases p with
      | stop =>
        left
        intro w hw
        have u := h w hw
        simp [hits] at u
        exact u
      | ask i u v =>
        rw [Legal] at l
        refine Or.inr ⟨i,l.1, (ih _ _ _).mpr ?_, (ih _ _ _).mpr ?_⟩
        · refine ⟨u,l.2.1,?_⟩
          intro w hw
          have q := h w hw.1
          simpa [hits,hw.2] using q
        · refine ⟨v,l.2.2,?_⟩
          intro w hw
          have q := h w hw.1
          simp [hits,hw.2] at q
          omega

-- Here a world labels every item. countOK may constrain any joint count vector.
def count (w : I → Bool) : List I → Nat
  | [] => 0
  | i :: rest => count w rest + (if w i then 1 else 0)

theorem arbitraryGroups {G : Type} (members : G → List I)
    (countOK : (G → Nat) → Prop) (r b : Nat) :
    feasible (fun (w : I → Bool) i => w i) (fun w => countOK (fun g => count w (members g)))
      (fun i => ∃ g, i ∈ members g) r b ↔
    ∃ p, Legal (fun i => ∃ g, i ∈ members g) b p ∧
      ∀ w : I → Bool, countOK (fun g => count w (members g)) →
        r ≤ hits (fun (v : I → Bool) i => v i) w p := by
  exact exactBudget _ _ _ _ _
#check arbitraryGroups
end Review

namespace Review
variable {I W : Type}
-- u reads the entire stream of test results, in chronological order.
def stream (label : W → I → Bool) (w : W) : Plan I → List Bool
  | .stop => []
  | .ask i l h => if label w i then true :: stream label w h
                  else false :: stream label w l

-- A payoff frontier described without trees. Each choice partitions the
-- remaining worlds into those producing a positive or negative next signal.
def row (label : W → I → Bool) (free : I → Prop)
    (u : List Bool → Nat) (f : W → Nat) : Nat → Prop
  | 0 => ∀ w, f w = u []
  | b+1 => (∀ w, f w = u []) ∨
    ∃ i, free i ∧ ∃ low high : W → Nat,
      row label (fun j => free j ∧ j ≠ i) (fun v => u (false :: v)) low b ∧
      row label (fun j => free j ∧ j ≠ i) (fun v => u (true :: v)) high b ∧
      ∀ w, f w = if label w i then high w else low w

theorem rowsExact (label : W → I → Bool) (free : I → Prop)
    (u : List Bool → Nat) (f : W → Nat) (b : Nat) :
    row label free u f b ↔
      ∃ p, Legal free b p ∧ ∀ w, f w = u (stream label w p) := by
  induction b generalizing free u f with
  | zero =>
    rw [row]
    constructor
    · intro h
      exact ⟨.stop,by simp [Legal],h⟩
    · intro h
      obtain ⟨p,l,e⟩ := h
      cases p with
      | stop => exact e
      | ask i l' h' => simp [Legal] at l
  | succ b ih =>
    rw [row]
    constructor
    · intro h
      rcases h with z | ⟨i,fi,lo,hi,rl,rh,eq⟩
      · exact ⟨.stop,by simp [Legal],z⟩
      · obtain ⟨l,ll,le⟩ := (ih _ _ _).mp rl
        obtain ⟨a,al,ae⟩ := (ih _ _ _).mp rh
        refine ⟨.ask i l a,?_,?_⟩
        · rw [Legal]
          exact ⟨fi,ll,al⟩
        · intro w
          rw [eq w,stream]
          cases q : label w i with
          | false => exact le w
          | true => exact ae w
    · intro h
      obtain ⟨p,l,e⟩ := h
      cases p with
      | stop => exact Or.inl e
      | ask i a c =>
        rw [Legal] at l
        refine Or.inr ⟨i,l.1,(fun w => u (false :: stream label w a)),
          (fun w => u (true :: stream label w c)),?_,?_,?_⟩
        · exact (ih _ _ _).mpr ⟨a,l.2.1,fun _ => rfl⟩
        · exact (ih _ _ _).mpr ⟨c,l.2.2,fun _ => rfl⟩
        · intro w
          rw [e w,stream]
          cases q : label w i <;> rfl

def frontier (label : W → I → Bool) (free : I → Prop)
    (u : List Bool → Nat) (b : Nat) : Nat → (W → Nat) → Prop
  | 0, f => ∀ w, f w = 0
  | m+1, f => ∃ a z : W → Nat, row label free u a b ∧
      frontier label free u b m z ∧ ∀ w, f w = a w + z w

def validMix (free : I → Prop) (b : Nat) : List (Plan I) → Prop
  | [] => True
  | p :: ps => Legal free b p ∧ validMix free b ps

def payoff (label : W → I → Bool) (u : List Bool → Nat) (w : W) :
    List (Plan I) → Nat
  | [] => 0
  | p :: ps => u (stream label w p) + payoff label u w ps

theorem frontierExact (label : W → I → Bool) (free : I → Prop)
    (u : List Bool → Nat) (b m : Nat) (f : W → Nat) :
    frontier label free u b m f ↔
    ∃ ps : List (Plan I), ps.length = m ∧ validMix free b ps ∧ ∀ w, f w = payoff label u w ps := by
  induction m generalizing f with
  | zero =>
    rw [frontier]
    constructor
    · intro h
      exact ⟨[],rfl,by simp [validMix],h⟩
    · intro e
      obtain ⟨ps,l,_,h⟩ := e
      cases ps with
      | nil => exact h
      | cons p ps => simp at l
  | succ m ih =>
    rw [frontier]
    constructor
    · intro h
      obtain ⟨a,z,ha,hz,e⟩ := h
      obtain ⟨p,l,eq⟩ := (rowsExact label free u a b).mp ha
      obtain ⟨ps,sz,v,ez⟩ := (ih z).mp hz
      refine ⟨p :: ps,?_,?_,?_⟩
      · rw [List.length_cons,sz]
      · rw [validMix]
        exact ⟨l,v⟩
      · intro w
        rw [e w,eq w,ez w,payoff]
    · intro e
      obtain ⟨ps,sz,v,eq⟩ := e
      cases ps with
      | nil => simp at sz
      | cons p ps =>
        rw [validMix] at v
        refine ⟨(fun w => u (stream label w p)),(fun w => payoff label u w ps),
          (rowsExact _ _ _ _ _).mpr ⟨p,v.1,fun _ => rfl⟩,
          (ih _).mpr ⟨ps,?_,v.2,fun _ => rfl⟩,?_⟩
        · rw [List.length_cons] at sz
          exact Nat.succ.inj sz
        · intro w
          rw [eq w,payoff]

-- Per-world means compare by cross multiplication. No enumeration,
-- distributional, or symmetry hypotheses. Repeated seeds encode weights.
theorem jointBudget (label : W → I → Bool) (free : I → Prop) (S : W → Prop)
    (u : List Bool → Nat) (b m a d : Nat) :
    (∃ f, frontier label free u b m f ∧ ∀ w, S w → m*a ≤ d*f w) ↔
    ∃ ps : List (Plan I), ps.length = m ∧ validMix free b ps ∧
      ∀ w, S w → m*a ≤ d*payoff label u w ps := by
  constructor
  · intro h
    obtain ⟨f,e,v⟩ := h
    obtain ⟨ps,sz,l,eq⟩ := (frontierExact _ _ _ _ _ _).mp e
    refine ⟨ps,sz,l,?_⟩
    intro w hw
    rw [← eq w]
    exact v w hw
  · intro h
    obtain ⟨ps,sz,l,v⟩ := h
    exact ⟨fun w => payoff label u w ps,
      (frontierExact _ _ _ _ _ _).mpr ⟨ps,sz,l,fun _ => rfl⟩,v⟩
#check jointBudget
end Review

namespace Review
variable {I W : Type}

def mass (f : W → Nat) : List W → Nat
 | [] => 0
 | w :: ws => f w + mass f ws

def bigger (a b : Nat) := if a ≤ b then b else a

theorem leftMax (a b : Nat) : a ≤ bigger a b := by
  unfold bigger
  split <;> omega
theorem rightMax (a b : Nat) : b ≤ bigger a b := by
  unfold bigger
  split <;> omega

def bestOf (f : I → Nat) : List I → Nat
 | [] => 0
 | i :: tail => bigger (f i) (bestOf f tail)

theorem within (f : I → Nat) (i : I) (xs : List I) (h : i ∈ xs) :
    f i ≤ bestOf f xs := by
  induction h with
  | head => exact leftMax _ _
  | tail _ _ ih => exact Nat.le_trans ih (rightMax _ _)

theorem split (flag : W → Bool) (a z : W → Nat) (ws : List W) :
    mass (fun w => if flag w then a w else z w) ws =
    mass (fun w => if flag w then a w else 0) ws +
    mass (fun w => if flag w then 0 else z w) ws := by
  induction ws with
  | nil => rfl
  | cons w ws ih =>
    simp only [mass]
    rw [ih]
    cases flag w <;> simp <;> omega

-- Keep the original list of labels. At a branch give inconsistent
-- placements zero utility. Repeated queries are removed by an availability bit.
def opt [DecidableEq I] (items : List I) (label : W → I → Bool) (ws : List W)
    (free : I → Bool) (u : W → List Bool → Nat) : Nat → Nat
 | 0 => mass (fun w => u w []) ws
 | b+1 => bigger (mass (fun w => u w []) ws)
    (bestOf (fun i => if free i then
      opt items label ws (fun j => free j && decide (j ≠ i))
        (fun w v => if label w i then u w (true :: v) else 0) b +
      opt items label ws (fun j => free j && decide (j ≠ i))
        (fun w v => if label w i then 0 else u w (false :: v)) b
      else 0) items)

def can (items : List I) (free : I → Bool) (i : I) := i ∈ items ∧ free i = true

theorem bound [DecidableEq I] (items : List I) (label : W → I → Bool) (ws : List W)
    (free : I → Bool) (u : W → List Bool → Nat) (b : Nat) (p : Plan I)
    (h : Legal (can items free) b p) :
    mass (fun w => u w (stream label w p)) ws ≤ opt items label ws free u b := by
  induction b generalizing free u p with
  | zero =>
    cases p with
    | stop => exact Nat.le_refl _
    | ask i l r => simp [Legal] at h
  | succ b ih =>
    rw [opt]
    cases p with
    | stop => exact leftMax _ _
    | ask i l r =>
      rw [Legal] at h
      have fi := h.1.2
      let next := fun j => free j && decide (j ≠ i)
      have e : can items next = (fun j => can items free j ∧ j ≠ i) := by
        funext j
        apply propext
        simp [can,next,and_assoc]
      have hl : Legal (can items next) b l := by rw [e]; exact h.2.1
      have hr : Legal (can items next) b r := by rw [e]; exact h.2.2
      have lo := ih next (fun w v => if label w i then 0 else u w (false::v)) l hl
      have hi := ih next (fun w v => if label w i then u w (true::v) else 0) r hr
      have eq : (fun w => u w (stream label w (.ask i l r))) =
          (fun w => if label w i then u w (true :: stream label w r)
            else u w (false :: stream label w l)) := by
        funext w
        rw [stream]
        cases label w i <;> rfl
      rw [eq,split (fun w => label w i)]
      refine Nat.le_trans ?_ (rightMax _ _)
      refine Nat.le_trans ?_ (within _ i items h.1.1)
      simp only [fi,if_true]
      exact Nat.add_le_add hi lo

theorem addMass (f g : W → Nat) (ws : List W) :
    mass (fun w => f w + g w) ws = mass f ws + mass g ws := by
  induction ws with
  | nil => rfl
  | cons w ws ih => simp only [mass,ih]; omega

theorem upper [DecidableEq I] (items : List I) (label : W → I → Bool) (ws : List W)
    (u : List Bool → Nat) (b : Nat) (ps : List (Plan I))
    (h : validMix (can items (fun _ => true)) b ps) :
    mass (fun w => payoff label u w ps) ws ≤
      ps.length * opt items label ws (fun _ => true) (fun _ => u) b := by
  induction ps with
  | nil =>
    simp only [payoff,List.length_nil,Nat.zero_mul]
    induction ws with
    | nil => exact Nat.le_refl _
    | cons w ws ih => simp only [mass,Nat.zero_add]; exact ih
  | cons p ps ih =>
    rw [validMix] at h
    simp only [List.length_cons,Nat.succ_mul,payoff]
    rw [addMass,Nat.add_comm (ps.length * _)]
    exact Nat.add_le_add (bound items label ws _ (fun _ => u) b p h.1) (ih h.2)

theorem exceed (f : W → Nat) (ws : List W) (a d : Nat)
    (h : ∀ w, w ∈ ws → a < d*f w) (ne : ws ≠ []) :
    ws.length*a < d*mass f ws := by
  induction ws with
  | nil => exact False.elim (ne rfl)
  | cons w ws ih =>
    have hw := h w (List.Mem.head _)
    have ht : ws.length*a ≤ d*mass f ws := by
      by_cases e : ws = []
      · simp [e,mass]
      · exact Nat.le_of_lt (ih (fun z hz => h z (List.Mem.tail _ hz)) e)
    rw [List.length_cons,Nat.succ_mul,mass,Nat.mul_add]
    omega

theorem ceiling [DecidableEq I] (items : List I) (label : W → I → Bool) (ws : List W)
    (ne : ws ≠ []) (u : List Bool → Nat) (b : Nat) (ps : List (Plan I))
    (h : validMix (can items (fun _ => true)) b ps) :
    ∃ w, w ∈ ws ∧ ws.length * payoff label u w ps ≤
      ps.length * opt items label ws (fun _ => true) (fun _ => u) b := by
  apply Classical.byContradiction
  intro no
  have a := upper items label ws u b ps h
  have t := exceed (fun w => payoff label u w ps) ws
    (ps.length * opt items label ws (fun _ => true) (fun _ => u) b) ws.length
    (fun w hw => Nat.lt_of_not_ge (fun hh => no ⟨w,hw,hh⟩)) ne
  exact Nat.lt_irrefl _ (Nat.lt_of_lt_of_le t (Nat.mul_le_mul_left ws.length a))

#check ceiling
end Review
namespace Review
-- Two groups of three. World w is the single unmarked index in the
-- affected group. Both positives must be found by the third test.
def cases6 : List Nat := [0,1,2,3,4,5]
def signal6 (w i : Nat) : Bool := decide (i / 3 = w / 3 ∧ i ≠ w)
def both : List Bool → Nat
 | [true,true,_] | [true,false,true] | [false,true,true] | [true,true] => 1
 | _ => 0

def query3 (x y z : Nat) : Plan Nat :=
  let last := Plan.ask z .stop .stop
  let rest := Plan.ask y last last
  Plan.ask x rest rest
def twoPlans := [query3 0 1 2,query3 3 4 5]

set_option maxHeartbeats 10000000 in
theorem exactSix :
    (∀ ps : List (Plan Nat), validMix (can cases6 (fun _ => true)) 3 ps →
        ∃ w, w ∈ cases6 ∧ 2 * payoff signal6 both w ps ≤ ps.length) ∧
    (validMix (can cases6 (fun _ => true)) 3 twoPlans ∧
        ∀ w, w ∈ cases6 → 2 * payoff signal6 both w twoPlans = twoPlans.length) := by
  constructor
  · intro ps h
    have eq : opt cases6 signal6 cases6 (fun _ => true) (fun _ => both) 3 = 3 := by decide
    obtain ⟨w,hw,le⟩ := ceiling cases6 signal6 cases6 (by simp [cases6]) both 3 ps h
    rw [eq] at le
    have len : cases6.length = 6 := rfl
    rw [len] at le
    exact ⟨w,hw,by omega⟩
  · constructor
    · simp [validMix,Legal,can,cases6,twoPlans,query3]
      repeat' apply And.intro
      all_goals decide
    · intro w hw
      cases hw with
      | head => decide
      | tail _ h =>
        cases h with
        | head => decide
        | tail _ h =>
          cases h with
          | head => decide
          | tail _ h =>
            cases h with
            | head => decide
            | tail _ h =>
              cases h with
              | head => decide
              | tail _ h =>
                cases h with
                | head => decide
                | tail _ h => cases h
#check exactSix
end Review

namespace Review
-- For each signal stream award one exactly if two positives have been seen.
def found : List Bool → Nat
 | [] => 0
 | x::xs => (if x then 1 else 0) + found xs
def both4 (s : List Bool) := if 2 ≤ found s then 1 else 0

def pairPlan (a b : Nat) : Plan Nat :=
  let last := Plan.ask b .stop .stop
  .ask a last last

def adaptive (x y z a b c : Nat) : Plan Nat :=
  .ask x (.ask a (pairPlan y z) (pairPlan b c)) (pairPlan y z)

def cycling := [adaptive 0 1 2 3 4 5, adaptive 1 2 0 4 5 3, adaptive 2 0 1 5 3 4,
                adaptive 3 4 5 0 1 2, adaptive 4 5 3 1 2 0, adaptive 5 3 4 2 0 1]

set_option maxHeartbeats 50000000 in
theorem adaptiveSix :
    (∀ ps : List (Plan Nat), validMix (can cases6 (fun _ => true)) 4 ps →
        ∃ w, w ∈ cases6 ∧ 6 * payoff signal6 both4 w ps ≤ ps.length * 5) ∧
    (validMix (can cases6 (fun _ => true)) 4 cycling ∧
        ∀ w, w ∈ cases6 → payoff signal6 both4 w cycling = 5) := by
  constructor
  · intro ps h
    have eq : opt cases6 signal6 cases6 (fun _ => true) (fun _ => both4) 4 = 5 := by decide
    obtain ⟨w,hw,le⟩ := ceiling cases6 signal6 cases6 (by simp [cases6]) both4 4 ps h
    rw [eq] at le
    exact ⟨w,hw,le⟩
  · constructor
    · simp [validMix,Legal,can,cases6,cycling,adaptive,pairPlan]
      repeat' apply And.intro
      all_goals decide
    · intro w hw
      cases hw with
      | head => decide
      | tail _ h =>
        cases h with
        | head => decide
        | tail _ h =>
          cases h with
          | head => decide
          | tail _ h =>
            cases h with
            | head => decide
            | tail _ h =>
              cases h with
              | head => decide
              | tail _ h =>
                cases h with
                | head => decide
                | tail _ h => cases h
#check adaptiveSix
end Review
namespace Review
variable {I W G : Type}

theorem pick (f : I → Nat) (xs : List I) (h : 0 < bestOf f xs) :
    ∃ i, i ∈ xs ∧ bestOf f xs = f i := by
  induction xs with
  | nil => simp [bestOf] at h
  | cons i xs ih =>
    rw [bestOf,bigger] at h ⊢
    by_cases e : f i ≤ bestOf f xs
    · rw [if_pos e] at h ⊢
      obtain ⟨j,hj,eq⟩ := ih h
      exact ⟨j,List.Mem.tail _ hj,eq⟩
    · rw [if_neg e]
      exact ⟨i,List.Mem.head _,rfl⟩

theorem maximize [DecidableEq I] (items : List I) (label : W → I → Bool)
    (ws : List W) (free : I → Bool) (u : W → List Bool → Nat) (b : Nat) :
    ∃ p, Legal (can items free) b p ∧
      mass (fun w => u w (stream label w p)) ws = opt items label ws free u b := by
  induction b generalizing free u with
  | zero => exact ⟨.stop,by simp [Legal],rfl⟩
  | succ b ih =>
    let nxt := fun i j => free j && decide (j ≠ i)
    let lo := fun i w v => if label w i then 0 else u w (false::v)
    let hi := fun i w v => if label w i then u w (true::v) else 0
    let f := fun i => if free i then opt items label ws (nxt i) (hi i) b +
        opt items label ws (nxt i) (lo i) b else 0
    let s := mass (fun w => u w []) ws
    rw [opt]
    change ∃ p, Legal (can items free) (b+1) p ∧
      mass (fun w => u w (stream label w p)) ws = bigger s (bestOf f items)
    by_cases e : bestOf f items ≤ s
    · refine ⟨.stop,by simp [Legal],?_⟩
      change s = bigger s (bestOf f items)
      unfold bigger
      split <;> omega
    · have pos : 0 < bestOf f items := by omega
      obtain ⟨i,mem,eq⟩ := pick f items pos
      have fi : free i = true := by
        cases h : free i with
        | true => rfl
        | false =>
          have z : f i = 0 := by simp [f,h]
          omega
      obtain ⟨l,ll,el⟩ := ih (nxt i) (lo i)
      obtain ⟨r,lr,er⟩ := ih (nxt i) (hi i)
      refine ⟨.ask i l r,?_,?_⟩
      · have a : can items (nxt i) = (fun j => can items free j ∧ j ≠ i) := by
          funext j
          apply propext
          simp [can,nxt,and_assoc]
        rw [a] at ll lr
        rw [Legal]
        exact ⟨⟨mem,fi⟩,ll,lr⟩
      · have arg : (fun w => u w (stream label w (.ask i l r))) =
            (fun w => if label w i then u w (true :: stream label w r)
              else u w (false :: stream label w l)) := by
          funext w
          rw [stream]
          cases label w i <;> rfl
        have be : bigger s (bestOf f items) = f i := by
          unfold bigger
          rw [if_pos (by omega : s ≤ bestOf f items),eq]
        rw [be,arg,split (fun w => label w i)]
        simp only [f,fi,if_true]
        exact Eq.trans (congrArg (fun x => x + mass (fun w => lo i w (stream label w l)) ws) er) (congrArg (fun y => opt items label ws (nxt i) (hi i) b + y) el)

def changeItems (g : I → I) : Plan I → Plan I
 | .stop => .stop
 | .ask i l h => .ask (g i) (changeItems g l) (changeItems g h)

theorem redirected (g : I → I) (inject : ∀ i j, g i = g j → i = j)
    (free dest : I → Prop) (pres : ∀ i, free i → dest (g i))
    (p : Plan I) (b : Nat) (h : Legal free b p) :
    Legal dest b (changeItems g p) := by
  induction b generalizing p free dest with
  | zero =>
    cases p with
    | stop => simp [changeItems,Legal]
    | ask i a c => simp [Legal] at h
  | succ b ih =>
    cases p with
    | stop => simp [changeItems,Legal]
    | ask i a c =>
      rw [Legal] at h
      rw [changeItems,Legal]
      have emb : ∀ j, (free j ∧ j ≠ i) → dest (g j) ∧ g j ≠ g i :=
        fun j hj => ⟨pres j hj.1,fun he => hj.2 (inject j i he)⟩
      exact ⟨pres i h.1,ih _ _ emb a h.2.1,ih _ _ emb c h.2.2⟩

theorem sameStream (label : W → I → Bool) (w z : W) (g : I → I)
    (matchLabel : ∀ i, label w (g i) = label z i) (p : Plan I) :
    stream label w (changeItems g p) = stream label z p := by
  induction p with
  | stop => rfl
  | ask i l h il ih => rw [changeItems,stream,stream,matchLabel,il,ih]

theorem sums (f : I → Nat) (a b : List I) (perm : List.Perm a b) :
    mass f a = mass f b := by
  induction perm with
  | nil => rfl
  | cons x h ih => simp only [mass,ih]
  | swap x y l => simp only [mass]; omega
  | trans _ _ l r => exact Eq.trans l r

theorem changeSum (f : W → Nat) (g : G → W) (a : List G) :
    mass f (a.map g) = mass (fun z => f (g z)) a := by
  induction a with
  | nil => rfl
  | cons x l ih => simp only [List.map_cons,mass,ih]

-- A list of item relabelings taking each placement once to every world
-- in an equally replicated world list. No conditions on any policy payoffs.
theorem valueAll [DecidableEq I] (items : List I) (label : W → I → Bool)
    (ws : List W) (ne : ws ≠ []) (u : List Bool → Nat) (b : Nat)
    (gs : List G) (actions : G → I → I) (act : G → W → W)
    (inj : ∀ g i j, actions g i = actions g j → i = j)
    (closed : ∀ g i, i ∈ items → actions g i ∈ items)
    (compat : ∀ g w i, label w (actions g i) = label (act g w) i)
    (orbit : ∀ w, w ∈ ws → List.Perm (gs.map (fun g => act g w)) ws) :
    let free := can items (fun _ => true)
    let v := opt items label ws (fun _ => true) (fun _ => u) b
    (∀ ps, validMix free b ps → ∃ w, w ∈ ws ∧
      ws.length * payoff label u w ps ≤ ps.length * v) ∧
    (∃ ps : List (Plan I), ps.length = gs.length ∧ validMix free b ps ∧
      ∀ w, w ∈ ws → payoff label u w ps = v) := by
  constructor
  · exact ceiling items label ws ne u b
  · obtain ⟨p,hp,ep⟩ := maximize items label ws (fun _ => true) (fun _ => u) b
    let a := fun g => changeItems (actions g) p
    have leg : ∀ l : List G, validMix (can items (fun _ => true)) b (l.map a) := by
      intro l
      induction l with
      | nil => simp [validMix]
      | cons g l ih =>
        rw [List.map_cons,validMix]
        exact ⟨redirected (actions g) (inj g) _ _
          (fun i hi => ⟨closed g i hi.1,rfl⟩) p b hp,ih⟩
    refine ⟨gs.map a,?_,leg gs,?_⟩
    · change (gs.map a).length = gs.length
      clear orbit
      induction gs with
      | nil => rfl
      | cons g gs ih => rw [List.map_cons,List.length_cons,List.length_cons,ih]
    · intro w hw
      have e : ∀ l : List G, payoff label u w (l.map a) =
          mass (fun z => u (stream label z p)) (l.map (fun g => act g w)) := by
        intro l
        induction l with
        | nil => rfl
        | cons g l ih =>
          rw [List.map_cons,List.map_cons,payoff,mass,ih]
          exact congrArg (fun s => u s + _) (sameStream label w (act g w) (actions g) (compat g w) p)
      rw [e,sums _ _ _ (orbit w hw)]
      exact ep
#check valueAll
end Review
