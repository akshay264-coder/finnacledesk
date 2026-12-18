# Code Generation Plan - Module 2

## Implementation Steps

### Part 1: Parse handbook into rules (build_index.py)

- [x] **Step 1.1:** Implement `split_into_rules()` function
  - Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
  - Create a list to store matches with their start positions
  - For each match, extract rule_id (group 1) and title (group 2)
  - Calculate text boundaries: from end of current heading to start of next heading (or end of text)
  - Extract and strip the text for each rule
  - Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
  - Return list of dicts with rule_id, title, text, full_content

### Part 2: Search handbook by similarity (handbook_search.py)

- [x] **Step 2.1:** Implement `search()` function
  - Call `embed_question(question)` to get the question vector
  - Call `open_collection()` to get the Chroma collection
  - Query the collection: `collection.query(query_embeddings=[vector], n_results=TOP_K)`
  - Extract results from nested structure: `ids[0]`, `distances[0]`, `metadatas[0]`
  - Build passage dicts: for each result, create dict with rule_id, title, text, source from metadata
  - Calculate score: `max(0, min(1, 1 - distance))` for each passage
  - Return list of passage dicts

### Part 3: Filter citations to real rule IDs (handbook_search.py)

- [x] **Step 3.1:** Implement `found_rule_ids()` function
  - Build set of rule IDs from passages: `{p["rule_id"] for p in passages}`
  - Use `RULE_ID.findall(reply)` to extract all rule IDs from reply
  - Filter IDs: keep only those in the found set
  - Remove duplicates while preserving order (use dict.fromkeys() or manual tracking)
  - Return filtered list

### Part 4: Testing and Verification

- [x] **Step 4.1:** Run module tests
  - Execute `uv run pytest tests/test_module2.py`
  - Verify all tests pass (live test skipped)
  - Quote the test summary line

- [x] **Step 4.2:** Build the index
  - Execute `uv run build_index.py`
  - Verify it ends with "Rules indexed: 12"
  - Quote the final output line

- [x] **Step 4.3:** Test meal question
  - Execute `uv run ask.py "What is my meal limit?" --as E012`
  - Verify FIN-001 appears in citations
  - Quote the citations section

- [x] **Step 4.4:** Test made-up rule
  - Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
  - Verify FIN-099 does not appear in citations
  - Quote the citations section (or note if empty/absent)

- [x] **Step 4.5:** Run full system check
  - Execute `uv run check.py`
  - Verify all lines pass
  - Quote the full output

## Expected Outcomes

After completing all steps:
- 12 rules are correctly parsed from the handbook
- Search returns the most relevant passages with scores between 0 and 1
- Only rule IDs found by the search appear as citations
- All tests pass
- The system correctly handles both real and made-up rule IDs
