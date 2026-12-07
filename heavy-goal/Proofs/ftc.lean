import Heavy.Statements.ftc

theorem Heavy.ftc : Heavy.ftc.Statement := fun _ _ _ _ h hi => intervalIntegral.integral_eq_sub_of_hasDerivAt h hi
