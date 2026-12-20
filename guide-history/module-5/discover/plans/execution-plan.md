# Module 5: Execution Plan

## Files to Change

### `links.py` (modify)
Fill in the four empty functions with their implementations:

1. **`sign(payload, key)`** - Use Python's `hmac` module with `hashlib.sha256` to create an HMAC signature. Encode the payload as UTF-8, compute the HMAC, and return the digest as 64 lowercase hexadecimal characters using `.hexdigest()`.

2. **`make_token(claim_id, decision, expires_at, key)`** - Build the payload by joining the three parts with dots: `f"{claim_id}.{decision}.{expires_at}"`. Call `sign()` on this payload with the key, then return the full token: `f"{payload}.{signature}"`.

3. **`check_token(token, key, now)`** - Parse the token with a regex matching `(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})`. If it doesn't match, return `("invalid", "", "")`. Extract the four parts, recalculate the signature by calling `sign()` on the first three parts joined with dots, compare it to the provided signature using `hmac.compare_digest()`, and return "invalid" if they don't match. Check if `now >= expires_at` and return "expired" if so. Otherwise return `("ok", claim_id, decision)`.

4. **`record_decision(conn, claim_id, new_status)`** - Execute one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` with parameters `(new_status, claim_id)`. Use `cursor.rowcount` to check if one row changed. Return `True` if `rowcount == 1`, else `False`. Do not commit.

## Tests to Write

No new test files needed. The module's tests are in the locked file `tests/test_module5.py` (11 tests):
- `test_the_signature_is_hmac_sha256_in_hex`
- `test_a_good_link_works`
- `test_a_changed_letter_is_refused`
- `test_a_link_signed_with_another_key_is_refused`
- `test_a_badly_formed_token_is_refused`
- `test_an_expired_link_is_refused`
- `test_the_first_click_records_the_decision`
- `test_a_second_click_changes_nothing`
- `test_a_claim_that_is_not_waiting_is_never_changed`

Run `uv run pytest tests/test_module5.py` to verify, then `uv run pytest` for all tests including earlier modules.

## Manual Testing

After the code passes pytest, test the full flow from the terminal:

1. **List waiting claims:** `uv run approvals.py list` should show Sneha's RC-10 (filed in Module 4). If no claim is waiting, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

2. **Decide a claim:** Copy one of the links from the list output and run `uv run approvals.py decide "<the Approve link>"`. It should print "Decision recorded: approved".

3. **Verify idempotency:** Run the same decide command again. It should print "Decision already recorded".

4. **Quality checks:** Run `uv run check.py` to verify all eight quality checks pass.

## What Will NOT Be Done

- No changes to `approvals.py`, `approval_pages.py`, `tests/test_module5.py`, or any other given files
- No web server testing (the terminal commands and pytest are sufficient)
- No new test files (the locked tests cover all requirements)
- No logging or printing of the secret key or tokens (security rule)
- No commit of `data/approval.key` (already in .gitignore)

## Order of Implementation

1. Import statements at the top of `links.py` (add `import hmac`, `import hashlib`, `import re`)
2. `sign()` - simplest function, used by the others
3. `make_token()` - calls `sign()`, straightforward string building
4. `check_token()` - most complex, requires regex parsing and validation logic
5. `record_decision()` - database function, uses cursor.rowcount

This order lets us test each piece before building on it.
