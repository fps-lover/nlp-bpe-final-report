"""Command-line interface for learning BPE merge rules."""

import argparse
from collections.abc import Sequence
from pathlib import Path

from bpe_toy.bpe import Vocabulary, get_vocabulary, learn_bpe

DEMO_VOCAB: Vocabulary = {
    ("l", "o", "w</w>"): 5,
    ("l", "o", "w", "e", "r</w>"): 2,
    ("n", "e", "w", "e", "s", "t</w>"): 6,
    ("w", "i", "d", "e", "s", "t</w>"): 3,
}


def main(argv: Sequence[str] | None = None) -> int:
    """Read the input, learn merges, and print one pair per line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="UTF-8 text file (default: built-in demo)")
    parser.add_argument("--merges", type=int, default=15, help="maximum merges (default: 15)")
    parser.add_argument(
        "--min-frequency", type=int, default=2, help="minimum pair frequency (default: 2)"
    )
    args = parser.parse_args(argv)
    input_path: Path | None = args.input
    vocab = DEMO_VOCAB
    try:
        if input_path is not None:
            with input_path.open(encoding="utf-8") as lines:
                vocab = get_vocabulary(lines)
        merges = learn_bpe(vocab, num_merges=args.merges, min_frequency=args.min_frequency)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    for pair in merges:
        print(pair)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
