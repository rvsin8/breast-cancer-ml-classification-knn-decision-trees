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
