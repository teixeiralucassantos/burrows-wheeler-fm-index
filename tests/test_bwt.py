import random

from burrows_wheeler_fm_index import FMIndex


def _naive_find_all(text, pattern):
    if not pattern:
        return []
    result = []
    start = 0
    while True:
        idx = text.find(pattern, start)
        if idx == -1:
            break
        result.append(idx)
        start = idx + 1
    return result


class TestFMIndex:
    def test_the_classic_banana_example(self):
        index = FMIndex("banana")
        assert index.search("ana") == _naive_find_all("banana", "ana")
        assert index.search("a") == [1, 3, 5]
        assert index.search("na") == [2, 4]
        assert index.search("z") == []

    def test_mississippi_overlapping_and_repeated_patterns(self):
        index = FMIndex("mississippi")
        for pattern in ["i", "ss", "issi", "ppi", "si"]:
            assert index.search(pattern) == _naive_find_all("mississippi", pattern)

    def test_matches_a_naive_scan_across_many_random_texts_and_patterns(self):
        """The strongest available correctness check: cross-checked
        against Python's own str.find-based scan (an obviously
        correct independent reference) across 80 random text/pattern
        combinations."""
        random.seed(7)
        alphabet = "abcd"
        for _ in range(80):
            text_len = random.randint(1, 50)
            text = "".join(random.choice(alphabet) for _ in range(text_len))
            index = FMIndex(text)
            pattern_len = random.randint(1, 4)
            pattern = "".join(random.choice(alphabet) for _ in range(pattern_len))
            assert index.search(pattern) == _naive_find_all(text, pattern), (text, pattern)

    def test_empty_pattern_and_unknown_character_return_no_matches(self):
        index = FMIndex("hello world")
        assert index.search("") == []
        assert index.search("xyz") == []

    def test_count_matches_the_length_of_search(self):
        index = FMIndex("abracadabra")
        for pattern in ["a", "ab", "bra", "cad"]:
            assert index.count(pattern) == len(index.search(pattern))
