# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting rule text, should a rule's text include the rule's own heading (e.g., "### FIN-001 Meals")?

**Options:**
- A. Yes, include the heading in the text field
- B. No, text starts after the heading (recommended)
- C. Include it in full_content but not in text
- D. Other (please describe)

**Recommendation:** B. The heading information is already captured in `rule_id` and `title` fields. The `text` field should contain only the paragraph content that follows the heading, stopping at the next heading. The `full_content` field combines the ID, title and text for embedding.

**Reason:** This matches how the test expects `full_content` to be formatted: "FIN-001 Meals\n\n{text}" (ID, space, title, two newlines, then text).

[Answer]: B 

---

## Question 2: Score edge cases
When converting Chroma's cosine distance to a score (1 - distance), how should we handle edge cases where the calculation might produce values outside [0, 1]?

**Options:**
- A. Trust Chroma always returns valid distances; no clamping needed (recommended)
- B. Clamp to [0, 1] using max(0, min(1, score))
- C. Raise an error if outside bounds
- D. Other (please describe)

**Recommendation:** B. Apply clamping to ensure the score stays within [0, 1]. Cosine distance should theoretically be in [0, 2], making (1 - distance) produce values in [-1, 1], but floating-point arithmetic can produce tiny errors. Clamping is defensive and matches the requirement "kept between 0 and 1".

**Reason:** The module rules explicitly state "score from 0 to 1", and "kept between 0 and 1". This suggests defensive bounds checking.

[Answer]: B

---

## Question 3: Rule ID extraction order
When finding rule IDs in the reply, should we preserve the order they appear in the reply or return them in some other order?

**Options:**
- A. Order as first mentioned in the reply (recommended)
- B. Order from the passages (by relevance score)
- C. Alphabetical order
- D. Other (please describe)

**Recommendation:** A. The docstring says "in the order the reply first names them", which clearly means the order they appear in the reply text, reading left to right.

**Reason:** This is explicitly stated in the task description and the function's docstring.

[Answer]: A

---

## Question 4: Multiple mentions of same ID
If a reply mentions the same rule ID multiple times (e.g., "Per FIN-001, meals are covered (FIN-001)"), should we include it once or multiple times in the result?

**Options:**
- A. Include each ID only once (recommended)
- B. Include it each time it appears
- C. Count mentions but return unique IDs
- D. Other (please describe)

**Recommendation:** A. Return each rule ID at most once, in the order it was first mentioned. The function returns a list of rule IDs for citation purposes, and citing the same rule multiple times would be redundant.

**Reason:** The test example shows `["FIN-001"]` as the result even though FIN-001 appears twice in the reply, confirming unique IDs only.

[Answer]: A

---

## Assumptions

1. **Rule heading format:** All rule headings in the handbook follow the pattern `### **{RULE_ID} {TITLE}**` as captured by the given `RULE_ID_PATTERN`.

2. **Text encoding:** The handbook text uses UTF-8 encoding, with Indian Rupee symbols (₹) and standard English punctuation.

3. **Empty rules:** There are no rules with empty text content (every rule has at least one paragraph between its heading and the next heading or end of document).

4. **Chroma query results:** The `collection.query()` method returns a dict with keys `ids`, `distances`, `metadatas`, and `documents`, each containing a list (one per query), with each list containing results in best-first order.

5. **Case sensitivity:** Rule IDs are case-sensitive (FIN-001 is different from fin-001), and the regex `\b[A-Z]+-\d{3}\b` will match only uppercase IDs.

6. **TOP_K limit:** If the collection has fewer than TOP_K (5) rules, `search()` should return all available rules, not raise an error.
