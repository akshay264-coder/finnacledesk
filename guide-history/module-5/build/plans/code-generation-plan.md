# Module 5: Code Generation Plan

## Step 1: Add imports
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` for SHA256
- [x] Add `import re` for regex pattern matching in token validation

## Step 2: Implement sign()
- [x] Remove the `raise NotImplementedError` line
- [x] Encode payload as UTF-8: `payload.encode('utf-8')`
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexdigest: `.hexdigest()` which gives 64 lowercase hex characters
- [x] Verify with test: `test_the_signature_is_hmac_sha256_in_hex`

## Step 3: Implement make_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Build payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the full token: `f"{payload}.{signature}"`
- [x] Verify with test: `test_a_good_link_works`

## Step 4: Implement check_token() structure validation
- [x] Remove the `raise NotImplementedError` line
- [x] Define regex pattern: `r'^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$'`
- [x] Match the token against the pattern
- [x] If no match, return `("invalid", "", "")`
- [x] Extract the four groups: claim_id, decision, expires_at_str, provided_signature

## Step 5: Implement check_token() signature verification
- [x] Build the payload from the first three parts: `f"{claim_id}.{decision}.{expires_at_str}"`
- [x] Calculate expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(expected_sig, provided_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Verify with tests: `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, `test_a_badly_formed_token_is_refused`

## Step 6: Implement check_token() expiry validation
- [x] Convert expires_at_str to int: `expires_at = int(expires_at_str)`
- [x] Check if expired: `if now >= expires_at:`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`
- [x] Verify with test: `test_an_expired_link_is_refused`

## Step 7: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line
- [x] Write SQL: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Execute with cursor: `cursor = conn.execute(sql, (new_status, claim_id))`
- [x] Check row count: `changed = cursor.rowcount == 1`
- [x] Return `True` if changed, `False` otherwise
- [x] Do NOT call `conn.commit()`
- [x] Verify with tests: `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, `test_a_claim_that_is_not_waiting_is_never_changed`

## Step 8: Run all Module 5 tests
- [x] Run `uv run pytest tests/test_module5.py`
- [x] Verify all 11 tests pass
- [x] Fix any failures before proceeding

## Step 9: Run all tests from earlier modules
- [x] Run `uv run pytest`
- [x] Verify all tests pass (including Module 1, 3a, 3b, 4)
- [x] Ensure no regressions

## Step 10: Manual terminal testing
- [x] Run `uv run approvals.py list` and verify output shows waiting claim with links
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<link>"` and verify "Decision recorded: approved"
- [x] Run the same decide command again and verify "Decision already recorded"

## Step 11: Quality checks
- [x] Run `uv run check.py`
- [x] Verify all 8 checks pass
- [x] Quote the output in the test report

## Step 12: Write test report
- [x] Document all test results with real quoted output
- [x] Confirm all success criteria are met
- [x] Stop and wait for student approval before Finish stage
