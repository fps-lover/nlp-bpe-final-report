# Original author: Rico Sennrich (subword-nmt, MIT license).
"""Learn subword merge rules with the toy BPE algorithm from Sennrich et al. (2016)."""

from collections import Counter
from collections.abc import Iterable, Mapping

type SymbolPair = tuple[str, str]
type Word = tuple[str, ...]
type Vocabulary = Mapping[Word, int]


def get_vocabulary(lines: Iterable[str]) -> Counter[Word]:
    """Count whitespace-delimited words represented as symbols with an end marker."""
    word_counts = Counter(word for line in lines for word in line.split())
    return Counter({(*word[:-1], word[-1] + "</w>"): count for word, count in word_counts.items()})


def get_stats(vocab: Vocabulary) -> Counter[SymbolPair]:
    """Count all adjacent pairs, weighting each occurrence by its word frequency."""
    pairs: Counter[SymbolPair] = Counter()
    for word, frequency in vocab.items():
        for index in range(len(word) - 1):
            pairs[word[index], word[index + 1]] += frequency
    return pairs


def merge_vocab(pair: SymbolPair, vocab: Vocabulary) -> Counter[Word]:
    """Merge non-overlapping occurrences left to right and combine identical entries."""
    merged_vocab: Counter[Word] = Counter()
    for word, frequency in vocab.items():
        merged_word: list[str] = []
        index = 0
        while index < len(word):
            if word[index : index + 2] == pair:
                merged_word.append(pair[0] + pair[1])
                index += 2
            else:
                merged_word.append(word[index])
                index += 1
        merged_vocab[tuple(merged_word)] += frequency
    return merged_vocab


def learn_bpe(vocab: Vocabulary, num_merges: int = 15, min_frequency: int = 2) -> list[SymbolPair]:
    """Return merge rules in learning order, breaking ties by first occurrence."""
    if num_merges < 0:
        raise ValueError("num_merges must be non-negative")
    if min_frequency < 1:
        raise ValueError("min_frequency must be at least 1")

    merges: list[SymbolPair] = []
    for _ in range(num_merges):
        pairs = get_stats(vocab)
        if not pairs:
            break
        best_pair, frequency = pairs.most_common(1)[0]
        if frequency < min_frequency:
            break
        merges.append(best_pair)
        vocab = merge_vocab(best_pair, vocab)
    return merges
