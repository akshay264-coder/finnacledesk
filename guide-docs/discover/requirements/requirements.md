# Requirements - Module 2: RAG over the Finance Handbook

## Goal
Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show only verified sources: rule IDs that the search actually found, never made-up IDs like FIN-099.

## Functional Requirements

### R1: Parse handbook into rule passages
**What:** `split_into_rules(text)` splits the cleaned handbook text into exactly 12 passages, one per rule, in the order they appear in the handbook.

**Detail:** Each passage is a dict with four fields:
- `rule_id`: the rule identifier extracted from the heading (e.g., "FIN-001")
- `title`: the rule name from the heading (e.g., "Meals")
- `text`: the rule's content starting after its heading and ending at the next heading (or end of document), with leading and trailing whitespace trimmed
- `full_content`: the text that will be embedded, formatted as `"{rule_id} {title}\n\n{text}"`

The function uses the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`, where group 1 is the rule ID and group 2 is the title.

**Tested by:** Test confirms 12 rules are returned, all have unique valid rule IDs matching the pattern `[A-Z]+-\d{3}`, and FIN-001's text contains "2,500" but not "FIN-003".

---

### R2: Search handbook by semantic similarity
**What:** `search(question)` returns the TOP_K (5) handbook passages most similar to the question, ordered best match first.

**Detail:** The function:
1. Converts the question to a vector using the given `embed_question()` helper (Gemini embeddings with task type RETRIEVAL_QUERY)
2. Opens the Chroma collection using the given `open_collection()` helper
3. Queries the collection with the question vector to get the closest passages by cosine similarity
4. Returns up to 5 passages, each as a dict with: `rule_id`, `title`, `text`, `source` (from Chroma metadata), and `score`
5. The score is 1 minus the cosine distance Chroma returns, clamped to stay between 0 and 1 (using `max(0, min(1, 1 - distance))`)
6. Passages are sorted best-first (highest score first)

**Tested by:** Test confirms the closest rule comes first, all scores are between 0 and 1, passages are sorted by descending score, and each passage has all required fields.

---

### R3: Filter citations to real rule IDs only
**What:** `found_rule_ids(reply, passages)` returns the rule IDs that appear in Gemini's reply AND were found by the search, in the order the reply first mentions them.

**Detail:** The function:
1. Extracts all rule IDs from the reply using the given `RULE_ID` regex pattern (`\b[A-Z]+-\d{3}\b`)
2. Builds a set of rule IDs that the search actually found (from the `passages` list)
3. Keeps only reply IDs that are in the found set
4. Returns them in the order they first appear in the reply (left to right)
5. Each ID appears at most once in the result, even if mentioned multiple times in the reply

This is plain Python with regex and set operations—no AI call.

**Tested by:** Test confirms that when the reply mentions "FIN-099 and FIN-001" but passages contain only FIN-001, the result is `["FIN-001"]`. The made-up FIN-099 is filtered out.

---

## Guardrails

### G1: No invented sources
**Risk:** Gemini might cite rule IDs that don't exist or weren't in the search results (hallucinated sources).

**Enforcement:** `found_rule_ids()` acts as a filter: `handler.py` calls it to build the citations list, keeping only IDs that appear in both the reply AND the passages the search returned. A made-up ID like FIN-099 never reaches the user as a citation.

**Tested by:** Test mocks the handler to return a reply mentioning FIN-099, confirms it's absent from the citations list.

---

### G2: Text boundaries preserved
**Risk:** A rule's text could accidentally include the next rule's content, making citations wrong.

**Enforcement:** `split_into_rules()` stops each rule's text at the start of the next heading (detected by `RULE_ID_PATTERN`), or at the end of the document. The text is trimmed to remove extra whitespace but includes everything between the two boundaries.

**Tested by:** Test confirms FIN-001's text does not contain "FIN-003" (the next rule).

---

### G3: Score range validity
**Risk:** Floating-point errors in cosine distance calculations could produce scores outside [0, 1].

**Enforcement:** After computing `score = 1 - distance`, apply clamping: `max(0, min(1, score))` to guarantee scores stay in [0, 1].

**Tested by:** Test confirms all returned scores satisfy `0.0 <= score <= 1.0`.

---

## Testing Summary

| Requirement | Test |
|-------------|------|
| R1: Parse handbook | `test_the_handbook_splits_into_its_12_rules()`, `test_each_rule_has_its_id_title_and_text()` |
| R2: Search by similarity | `test_the_closest_rule_comes_first()`, `test_passages_are_best_first_with_all_their_fields()` |
| R3: Filter citations | `test_only_rule_ids_the_search_found_are_kept()`, `test_a_made_up_rule_is_never_shown_as_a_source()` |
| G1: No invented sources | `test_a_made_up_rule_is_never_shown_as_a_source()` |
| G2: Text boundaries | `test_each_rule_has_its_id_title_and_text()` (checks "FIN-003" not in FIN-001) |
| G3: Score validity | `test_passages_are_best_first_with_all_their_fields()` (checks `0.0 <= s <= 1.0`) |

All tests are in the locked `tests/test_module2.py` file. The live test (requires index and API key) verifies FIN-001 appears in the top 3 results for "What is my meal limit?"
