// Safe idempotent repair for candidates loaded with the pre-release ExitAward label.
MATCH (rule:PolicyRule:ExitAward)
WHERE rule.rule_type='EXIT_AWARD' AND rule.rule_code IS NOT NULL
SET rule:ExitAwardRule
REMOVE rule:ExitAward
RETURN count(rule) AS repaired_policy_rules;

CALL { MATCH (award:ExitAward) RETURN count(award) AS canonical_exit_awards }
CALL { MATCH (rule:PolicyRule:ExitAwardRule) RETURN count(rule) AS policy_exit_award_rules }
RETURN canonical_exit_awards,policy_exit_award_rules;

