namespace N
class Setting where
  a : Nat
  b : Nat
  ha : 0 < a
def twice [Setting] : Nat := 2 * Setting.a
end N
