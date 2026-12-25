"""The Burrows-Wheeler transform (BWT) plus an FM-index built on
top of it - built from scratch - let an arbitrary pattern be
searched for inside a text without ever scanning the text
character by character at query time. The BWT itself permutes the
text's characters into an order that clusters same-context
characters together (useful for compression); the FM-index adds a
compact rank structure over that permutation that lets a search
narrow down the range of matching suffixes one pattern character at
a time, from the pattern's *last* character backward to its first.

## Why a unique sentinel character (`\\x00`, guaranteed smaller
than every character actually in the text) is appended to the text
before building the suffix array, rather than building the suffix
array over the raw text directly

Without a sentinel, several suffixes of the same text can tie when
compared directly against each other (for example `"banana"` has
two suffixes starting with "ana" that only differ once you fall off
the end of one of them and wrap or terminate differently), leaving
the sort order ill-defined and non-reproducible. Appending one
character that is guaranteed to sort before every other character
and to appear nowhere else in the text turns every suffix
comparison into a strict, total order - any two suffixes now differ
genuinely, because the sentinel terminates comparisons unambiguously
rather than needing to decide what happens "past the end" during a
comparison.

## Why backward search extends the matching pattern one character
at a time from its *last* character to its *first*, rather than
forward from the first character to the last

The entire FM-index mechanism (the "LF-mapping": given a row's first
column and its position, finding where that same character sits in
the last column, and vice versa) is built around the relationship
between the first and last columns of the BWT matrix, and that
relationship is only usable in the backward direction - given the
range of sorted suffixes matching a short pattern, extending it by
prepending a new character in front is what backward search computes
directly via the FM-index's rank data. There's no equivalent forward
extension operation without additional index structures (like a
suffix array sample reversed), so the entire search strategy is
built to prepend rather than append matched characters.

## Why occurrence counts for each character are kept as the
full "occ(character, index)" table (a cumulative count array per
character up to each position), rather than scanning the last
column to count on demand for every character during every query

Backward search performs one rank lookup per pattern character per
narrowing step, and if that lookup itself required scanning a
portion of the BWT string each time, the total search cost would
scale with both the BWT's length and the pattern's length together
- defeating the entire purpose of pre-computing an index instead of
rescanning the text. Pre-computing the cumulative count for every
character at every position (an O(n * alphabet size) one-time cost)
turns each rank lookup during a search into a single O(1) array
read, so a query's cost scales only with the pattern's length, not
the text's.
"""

from __future__ import annotations

__all__ = ["burrows_wheeler_transform", "FMIndex"]

_SENTINEL = "\x00"


def _build_suffix_array(text):
    n = len(text)
    suffixes = list(range(n))
    suffixes.sort(key=lambda i: text[i:])
    return suffixes


def burrows_wheeler_transform(text):
    """Returns `(bwt_string, suffix_array)` for `text` with a
    sentinel character appended internally."""
    padded = text + _SENTINEL
    suffix_array = _build_suffix_array(padded)
    bwt = "".join(padded[(i - 1) % len(padded)] for i in suffix_array)
    return bwt, suffix_array


class FMIndex:
    """An FM-index supporting exact substring search via backward
    search over the Burrows-Wheeler transform, with no scan of the
    original text at query time."""

    def __init__(self, text):
        self._padded_text = text + _SENTINEL
        self._bwt, self._suffix_array = burrows_wheeler_transform(text)
        self._build_rank_structures()

    def _build_rank_structures(self):
        n = len(self._bwt)
        alphabet = sorted(set(self._bwt))

        # occurrence[char][i] = count of `char` in bwt[0:i]
        self._occurrence = {c: [0] * (n + 1) for c in alphabet}
        for i, c in enumerate(self._bwt):
            for other in alphabet:
                self._occurrence[other][i + 1] = self._occurrence[other][i]
            self._occurrence[c][i + 1] = self._occurrence[c][i] + 1

        # C[char] = number of characters in bwt strictly smaller than `char`
        self._first_column_start = {}
        total = 0
        for c in alphabet:
            self._first_column_start[c] = total
            total += self._occurrence[c][n]

    def _occ(self, char, index):
        if char not in self._occurrence:
            return 0
        return self._occurrence[char][index]

    def search(self, pattern):
        """Returns a sorted list of every starting index in the
        original text where `pattern` occurs (possibly empty)."""
        if not pattern:
            return []

        low, high = 0, len(self._bwt)
        for char in reversed(pattern):
            if char not in self._first_column_start:
                return []
            low = self._first_column_start[char] + self._occ(char, low)
            high = self._first_column_start[char] + self._occ(char, high)
            if low >= high:
                return []

        return sorted(self._suffix_array[i] for i in range(low, high))

    def count(self, pattern):
        return len(self.search(pattern))
