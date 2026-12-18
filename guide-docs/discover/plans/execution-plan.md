# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()` implementation
**Function:** `split_into_rules(text: str) -> list[dict]`  
**Location:** Lines 51-62 (replace the `NotImplementedError`)

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the text, capturing start positions
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from the end of the current heading to the start of the next heading (or end of document)
- Strip leading/trailing whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Lines affected:** Approximately 10-15 lines to replace the NotImplementedError

---

### 2. `handbook_search.py` - Add `search()` implementation
**Function:** `search(question: str) -> List[dict]`  
**Location:** Lines 48-56 (replace the `NotImplementedError`)

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Call `collection.query(query_embeddings=[question_vector], n_results=TOP_K)` to get the closest passages
- Extract ids, distances, and metadatas from the query result (they're nested: result["ids"][0], etc.)
- For each result, build a dict with rule_id, title, text, source (from metadata), and score (1 - distance, clamped)
- Return the list of passage dicts

**Lines affected:** Approximately 15-20 lines to replace the NotImplementedError

---

### 3. `handbook_search.py` - Add `found_rule_ids()` implementation
**Function:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`  
**Location:** Lines 59-65 (replace the `NotImplementedError`)

**Changes:**
- Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Filter to keep only IDs that are in the found set
- Remove duplicates while preserving order (using a seen set or dict.fromkeys trick)
- Return the filtered list

**Lines affected:** Approximately 5-8 lines to replace the NotImplementedError

---

## Tests to Run

### 1. Module tests: `uv run pytest tests/test_module2.py`
Verify all tests pass (the live test is skipped unless RUN_LIVE=1):
- `test_the_handbook_splits_into_its_12_rules`: 12 rules with valid IDs
- `test_each_rule_has_its_id_title_and_text`: FIN-001 has correct title, text contains "2,500", text excludes "FIN-003"
- `test_the_closest_rule_comes_first`: fake index returns FIN-003 first with score > 0.99
- `test_passages_are_best_first_with_all_their_fields`: scores descending, all in [0,1], all fields present
- `test_only_rule_ids_the_search_found_are_kept`: FIN-099 filtered out, FIN-001 kept
- `test_a_made_up_rule_is_never_shown_as_a_source`: handler citations exclude FIN-099

### 2. Build index: `uv run build_index.py`
Verify it ends with "Rules indexed: 12" (confirms split_into_rules works with real handbook and Gemini embeddings)

### 3. Live search test: `uv run ask.py "What is my meal limit?" --as E012`
Verify:
- Reply mentions FIN-001
- Citations list includes FIN-001
- All citation IDs are ones that appear in the reply

### 4. Made-up rule test: `uv run ask.py "What does rule FIN-099 say?" --as E012`
Verify:
- Reply doesn't cite FIN-099 as a source (even if Gemini mentions it)
- Citations list is empty or contains only rules the search found

### 5. Full setup check: `uv run check.py`
Verify all checks pass (environment, endpoints, Gemini, tracing, handler)

---

## What We Will NOT Do

- **Not changing** the given parts of `build_index.py`: `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, `main()`, or the import statements
- **Not changing** the given parts of `handbook_search.py`: `open_collection()`, `embed_question()`, constants, or imports
- **Not changing** `handler.py`, `main.py`, `ui/`, `gemini_client.py`, or any other application files
- **Not changing** the locked test file `tests/test_module2.py`
- **Not changing** library versions in `pyproject.toml` (chromadb stays at 1.5.9)
- **Not adding** conversation history or multi-turn search (that's Module 3)
- **Not optimizing** chunk size or embedding parameters (the given embedding setup is fixed)
- **Not creating** a separate index for each user (single shared index for all employees)

---

## Work Estimate
One unit of work: three function implementations that parse text, query Chroma, and filter IDs using regex and sets.
