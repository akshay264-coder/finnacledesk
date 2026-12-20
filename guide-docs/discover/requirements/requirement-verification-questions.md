# Module 5: Requirements Verification Questions

## Question 1: Token structure validation strictness
When validating a token's structure, should we reject tokens where the claim ID doesn't match the pattern `EXP-\d+` (like "EXP-0035"), or should we accept any claim ID format that the database might contain?

**Options:**
- A. Reject tokens where the claim ID doesn't match `EXP-\d+` exactly
- B. Accept any non-empty claim ID as long as the rest of the token is well-formed
- C. Only validate that the claim ID field is present, not its format
- D. Other (please describe)

**Recommended:** A
**Why:** The tests show the pattern `EXP-\d+`, and strict validation means forged tokens with wrong formats fail early. The TOKEN_PATTERN in approvals.py also enforces this.

[Answer]: A

---

## Question 2: Signature comparison implementation
The rule says "compare signatures with `hmac.compare_digest`, never `==`". Should this constant-time comparison apply only to the signature itself, or also to other token parts like the decision type?

**Options:**
- A. Use `hmac.compare_digest` only for the 64-character signature comparison
- B. Use `hmac.compare_digest` for all string comparisons in token validation
- C. Use `hmac.compare_digest` for signature and decision, but not for timestamps
- D. Other (please describe)

**Recommended:** A
**Why:** Constant-time comparison matters for the signature because an attacker could try to guess it byte by byte by measuring response time. For decision type ("approve" vs "reject") and other parts, standard comparison is fine since they're not secrets.

[Answer]: A

---

## Question 3: Expiry boundary condition
The docstring says "now is at or after the expiry" means expired. Should a token with expiry timestamp equal to now be considered expired or still valid?

**Options:**
- A. Expired (now >= expiry means expired)
- B. Valid (only now > expiry means expired)
- C. Valid for a 1-second grace period
- D. Other (please describe)

**Recommended:** A
**Why:** The docstring explicitly says "at or after", and the test `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"` confirms that now == expiry means expired.

[Answer]: A

---

## Question 4: Empty or whitespace-only claim ID in database
When `record_decision()` runs its guarded UPDATE, should it handle the case where claim_id might be empty or only whitespace, or can we assume the database schema prevents this?

**Options:**
- A. Assume the database schema (PRIMARY KEY) prevents empty claim_id
- B. Add explicit validation that claim_id is not empty before the UPDATE
- C. Let the database raise an error if claim_id is invalid
- D. Other (please describe)

**Recommended:** A
**Why:** The function's contract says it receives a claim_id and the database has claim_id as PRIMARY KEY, which prevents empty values. The function's job is the atomic update, not input validation.

[Answer]: A

---

## Question 5: Return value when decision is "approve" vs "reject"
The `check_token()` function returns the decision as "approve" or "reject" (from the token), but `record_decision()` receives a new_status like "approved" or "rejected" (past tense). Should `check_token()` validate that the decision is exactly "approve" or "reject", or accept any value?

**Options:**
- A. Validate that decision is exactly "approve" or "reject"
- B. Accept any non-empty decision string
- C. Convert "approved"/"rejected" to "approve"/"reject" if needed
- D. Other (please describe)

**Recommended:** A
**Why:** The TOKEN_PATTERN in approvals.py enforces `(approve|reject)` exactly, and the test verifies this. Only these two decisions are valid for manager links.

[Answer]: A

---

## Question 6: Character encoding for HMAC signature
The `sign()` docstring says "payload (as UTF-8)". Should we explicitly encode the payload as UTF-8, or rely on Python's default encoding?

**Options:**
- A. Explicitly encode as UTF-8: `payload.encode('utf-8')`
- B. Use Python's default encoding: `payload.encode()`
- C. Accept bytes directly without encoding
- D. Other (please describe)

**Recommended:** A
**Why:** Explicit is better than implicit, especially for security-critical cryptographic operations. UTF-8 encoding must be consistent between signing and verification, so stating it explicitly in the code matches the contract.

[Answer]: A

---

## Assumptions

1. **Database connection is valid:** The `conn` parameter passed to `record_decision()` is an open, valid SQLite connection with the claims table already created.

2. **Transaction management is external:** `record_decision()` does not commit or rollback; `approvals.py` manages the transaction boundaries (confirmed by the rule and the code in approvals.py's `decide()` function).

3. **Key is 32 bytes:** The signing key is always 32 bytes (confirmed by `_load_key()` in approvals.py creating 32 random bytes).

4. **Timestamps are integers:** The expiry and now parameters are Unix timestamps (seconds since 1970) as integers, not floats or datetime objects.

5. **No logging of sensitive data:** The functions don't log the key, signatures, or tokens themselves (only outcomes), respecting the rule "Never print, log or commit the key."

6. **Status values are exact:** The database stores status as "manager_review", "approved", "rejected", etc., exactly as shown in the given files, with no case variations.
