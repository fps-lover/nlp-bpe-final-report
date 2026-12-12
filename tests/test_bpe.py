import pytest

from bpe_toy.bpe import SymbolPair, get_stats, get_vocabulary, learn_bpe, merge_vocab


def test_vocabulary_splits_whitespace_and_marks_word_ends() -> None:
    assert get_vocabulary(["猫猫\t a", "", " 猫猫\n"]) == {("猫", "猫</w>"): 2, ("a</w>",): 1}


def test_pair_counts_include_repetitions_and_word_frequencies() -> None:
    assert get_stats({("a", "a", "a"): 3, ("a", "b</w>"): 2}) == {("a", "a"): 6, ("a", "b</w>"): 2}


def test_merge_matches_whole_symbols_without_overlapping() -> None:
    vocab = {("a", "a", "a"): 2, ("ba", "a"): 1}
    assert merge_vocab(("a", "a"), vocab) == {("aa", "a"): 2, ("ba", "a"): 1}
    assert vocab == {("a", "a", "a"): 2, ("ba", "a"): 1}


def test_merge_combines_frequencies_when_entries_become_identical() -> None:
    assert merge_vocab(("a", "b"), {("a", "b", "c"): 2, ("ab", "c"): 3}) == {("ab", "c"): 5}


@pytest.mark.parametrize(
    ("text", "num_merges", "min_frequency", "expected"),
    [
        ("", 15, 2, []),
        ("a a b b", 15, 2, []),
        ("ab ab", 0, 2, []),
        ("ab ab", 15, 3, []),
        ("ab", 15, 1, [("a", "b</w>")]),
        ("cd ab ab cd", 1, 2, [("c", "d</w>")]),
    ],
    ids=["empty", "no-pairs", "zero-merges", "below-threshold", "frequency-one", "first-seen-tie"],
)
def test_learn_bpe_limits_and_ties(
    text: str, num_merges: int, min_frequency: int, expected: list[SymbolPair]
) -> None:
    assert learn_bpe(get_vocabulary([text]), num_merges, min_frequency) == expected


@pytest.mark.parametrize(
    ("num_merges", "min_frequency", "message"),
    [(-1, 2, "num_merges must be non-negative"), (15, 0, "min_frequency must be at least 1")],
)
def test_learn_bpe_validates_parameters(num_merges: int, min_frequency: int, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        learn_bpe({}, num_merges, min_frequency)
