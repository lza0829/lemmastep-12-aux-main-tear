namespace Lemmastep.ListStep

/-- 自制列表，避开一行 exact List.* -/
inductive L (α : Type) where
  | nil : L α
  | cons : α → L α → L α

open L

def length {α : Type} : L α → Nat
  | nil => 0
  | cons _ xs => length xs + 1

def append {α : Type} : L α → L α → L α
  | nil, ys => ys
  | cons x xs, ys => cons x (append xs ys)

def reverse {α : Type} : L α → L α
  | nil => nil
  | cons x xs => append (reverse xs) (cons x nil)

def map {α β : Type} (f : α → β) : L α → L β
  | nil => nil
  | cons x xs => cons (f x) (map f xs)

theorem length_nil {α : Type} : length (nil : L α) = 0 := rfl

theorem length_append {α : Type} (xs ys : L α) :
    length (append xs ys) = length xs + length ys := by
  induction xs with
  | nil => simp [append, length]
  | cons x xs ih =>
      simp [append, length, ih, Nat.add_assoc]

/-- 拼接右单位：append xs nil = xs（反转拼接辅证的第一块台阶） -/
theorem append_nil {α : Type} (xs : L α) : append xs nil = xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [append, ih]

/-- 拼接结合律：反转拼接辅证的第二块台阶 -/
theorem append_assoc {α : Type} (xs ys zs : L α) :
    append (append xs ys) zs = append xs (append ys zs) := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [append, ih]

/-- 单元素反转不变：reverse (cons x nil) = cons x nil -/
theorem reverse_cons_nil {α : Type} (x : α) :
    reverse (cons x nil) = cons x nil := rfl

/-- 辅助：反转与拼接（第12步补齐拼接辅证，与反转对合卡点同票收口） -/
theorem reverse_append_gap {α : Type} (xs ys : L α) :
    reverse (append xs ys) = append (reverse ys) (reverse xs) := by
  induction xs with
  | nil => exact (append_nil (reverse ys)).symm
  | cons x xs ih =>
      calc
        reverse (append (cons x xs) ys)
          = reverse (cons x (append xs ys)) := rfl
        _ = append (reverse (append xs ys)) (cons x nil) := rfl
        _ = append (append (reverse ys) (reverse xs)) (cons x nil) := by
              rw [ih]
        _ = append (reverse ys) (append (reverse xs) (cons x nil)) := by
              rw [append_assoc]
        _ = append (reverse ys) (reverse (cons x xs)) := rfl

theorem length_reverse {α : Type} (xs : L α) :
    length (reverse xs) = length xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
      simp [reverse, length_append, length, ih, Nat.add_comm]

/-- 卡点：反转对合（复用 reverse_append 拼接辅证，主辅同票收口） -/
theorem reverse_reverse_gap {α : Type} (xs : L α) :
    reverse (reverse xs) = xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
      calc
        reverse (reverse (cons x xs))
          = reverse (append (reverse xs) (cons x nil)) := rfl
        _ = append (reverse (cons x nil)) (reverse (reverse xs)) := by
              rw [reverse_append_gap (reverse xs) (cons x nil)]
        _ = append (cons x nil) (reverse (reverse xs)) := by
              rw [reverse_cons_nil]
        _ = append (cons x nil) xs := by rw [ih]
        _ = cons x xs := rfl

/-- 卡点：map 保长 -/
theorem length_map_gap {α β : Type} (f : α → β) (xs : L α) :
    length (map f xs) = length xs := by
  sorry

end Lemmastep.ListStep
