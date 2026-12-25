# burrows-wheeler-fm-index

The Burrows-Wheeler transform (BWT) plus an FM-index built on top
of it - built entirely from scratch - let an arbitrary pattern be
searched for inside a text without ever scanning the text character
by character at query time. The BWT permutes the text's characters
into an order that clusters same-context characters together; the
FM-index adds a compact rank structure that lets a search narrow
down the range of matching suffixes one pattern character at a
time, from the pattern's last character backward to its first.

## Decisions worth knowing

- **A unique sentinel character is appended before building the
  suffix array**, rather than sorting the raw text's suffixes
  directly: without it, suffixes can tie in ways that leave the
  sort order ill-defined - a sentinel guaranteed smaller than every
  real character and appearing only once turns every comparison
  into a strict, total order.
- **Backward search extends the pattern from its last character to
  its first**, not the other way around: the FM-index's LF-mapping
  only supports narrowing a match by prepending a new character in
  front, since that's the direction the relationship between the
  BWT's first and last columns actually encodes.
- **Occurrence counts are pre-computed as a full cumulative table**,
  rather than scanned on demand per query: this turns each rank
  lookup during a search into an O(1) array read, so a query's cost
  scales only with the pattern's length, not the text's.

## Usage

```python
from burrows_wheeler_fm_index import FMIndex

index = FMIndex("mississippi")
index.search("ssi")  # [2, 5]
index.count("i")     # 4
```

## Tests

`pytest` (5 tests) plus an end-to-end demo searching a short
sentence and timing a query against a 24,000-character text.

- `test_matches_a_naive_scan_across_many_random_texts_and_patterns`
  is the strongest available correctness check: cross-checked
  against Python's own `str.find`-based scan across 80 random
  text/pattern combinations.

## Known limitations

- The suffix array is built with a straightforward
  comparison-based sort (`O(n^2 log n)` in the worst case via
  Python's slicing-based suffix comparisons), not a linear-time
  suffix array construction algorithm - fine for the text sizes
  this is meant for, not for indexing gigabyte-scale genomes.
- No support for approximate matching (mismatches or indels); this
  implements exact substring search only.
