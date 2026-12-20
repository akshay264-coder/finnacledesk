# Module 5: Requirements

## Goal

Implement four cryptographic and database functions in `links.py` that make manager approval links tamper-proof and ensure decisions are recorded exactly once, even if the manager clicks twice. The functions are `sign()` for HMAC-SHA256 signatures, `make_token()` to build signed tokens, `check_token()` to validate them, and `record_decision()` to atomically record the first click only.

## Functional Requirements

### FR1: HMAC-SHA256 signature generation
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload string (encoded as UTF-8) using the given key, returning exactly 64 lowercase hexadecimal characters.

**How tested:** The test `test_the_signature_is_hmac_sha256_in_hex()` verifies that `sign("EXP-0035.approve.1800172800", KEY)` produces the expected 64-character hex string, that different payloads produce different signatures, that different keys produce different signatures, and that all characters are lowercase hex digits.

### FR2: Token creation with correct structure
`make_token(claim_id, decision, expires_at, key)` builds a token in the exact form `claim_id.decision.expires_at.signature`, where the signature is the result of calling `sign()` on the first three parts joined by dots.

**How tested:** The test `test_a_good_link_works()` verifies the token starts with the claim_id and decision, has exactly three dots (four parts), and that `check_token()` returns `("ok", claim_id, decision)` for a freshly made token.

### FR3: Token validation rejects tampering
`check_token(token, key, now)` validates the token's structure (claim ID matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex characters), recalculates the signature from the first three parts, and compares it with `hmac.compare_digest()`. Any mismatch or structural defect returns `("invalid", "", "")`.

**How tested:** The tests `test_a_changed_letter_is_refused()` and `test_a_link_signed_with_another_key_is_refused()` and `test_a_badly_formed_token_is_refused()` verify that changing any part of the token (claim ID, decision, expiry, or signature), using a different key, or passing malformed input all result in "invalid".

### FR4: Token validation rejects expired links
`check_token()` returns `("expired", claim_id, decision)` when the now timestamp is at or after the expiry timestamp, even if the signature is valid. At expiry exactly (now == expiry), the token is expired.

**How tested:** The test `test_an_expired_link_is_refused()` verifies that a token with expiry `NOW - 1` checked at `NOW` returns "expired", and that a token with expiry exactly `NOW` checked at `NOW` also returns "expired".

### FR5: First click wins via guarded UPDATE
`record_decision(conn, claim_id, new_status)` executes a single UPDATE statement that sets `status = new_status` and `decided_by = 'manager'` WHERE `claim_id` matches AND `status = 'manager_review'`. The function returns `True` if the UPDATE changed a row (this click was first), or `False` if it changed zero rows (someone already decided).

**How tested:** The test `test_the_first_click_records_the_decision()` verifies that the first call returns `True` and writes "approved" and "manager" to the database. The test `test_a_second_click_changes_nothing()` verifies that a second call returns `False` and leaves the first decision unchanged.

### FR6: No decision recorded for claims not waiting
`record_decision()` only changes claims with `status = 'manager_review'`. If the claim has any other status (for example "refused" or "approved"), the WHERE clause fails, the row count is zero, and the function returns `False`.

**How tested:** The test `test_a_claim_that_is_not_waiting_is_never_changed()` sets the claim's status to "refused", calls `record_decision()` with "approved", and verifies the function returns `False` and the status remains "refused".

## Guardrails

### G1: Signature comparison is constant-time
The signature comparison in `check_token()` uses `hmac.compare_digest()`, never `==`, so the time taken does not reveal which characters of a forged signature were correct. This prevents timing attacks where an attacker tries to guess the signature byte by byte by measuring response time differences.

**How enforced:** The code uses `hmac.compare_digest(expected_sig, provided_sig)` for the 64-character signature comparison. This function is specifically designed to compare secrets in constant time regardless of how much of the input matches.

### G2: No commit inside record_decision()
`record_decision()` does not call `conn.commit()` or `conn.rollback()`. The transaction is managed by `approvals.py` which wraps the call in `BEGIN IMMEDIATE` and `COMMIT` or `ROLLBACK`, ensuring the decision and the approval_requests update happen atomically.

**How enforced:** The function's code has no `commit()` or `rollback()` call. The docstring states "Don't commit: approvals.py runs this inside its own transaction," and the test functions pass in-memory databases where any unexpected commit would be visible.

### G3: Race conditions are impossible
Two clicks at the same moment both run the guarded UPDATE. The database's row-level locking means only one UPDATE can match the WHERE clause `status = 'manager_review'`; the second sees the status already changed and matches zero rows. No intermediate SELECT is needed, so there is no window where both clicks could read "manager_review" and both proceed to write.

**How enforced:** The function uses a single UPDATE statement with `status = 'manager_review'` in the WHERE clause. SQLite's default isolation level (DEFERRED for reads, IMMEDIATE for the transaction in approvals.py) ensures the first UPDATE to execute locks the row, and the second sees the updated status.

## Summary

The four functions implement tamper-proof approval links using HMAC-SHA256 (a secret signature that breaks if anything changes) and atomic "first click wins" logic (a single SQL UPDATE that only succeeds for the first click). Every piece is testable in isolation: `sign()` and `make_token()` with direct output checks, `check_token()` with tampered inputs, and `record_decision()` with in-memory databases and concurrent scenarios.
