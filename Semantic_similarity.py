"""Estimate word similarity from sentence-level co-occurrence.

Based on starter code by Michael Guerzhoy (November 14, 2016).
"""

import argparse
import math
import re
from itertools import combinations
from pathlib import Path


SENTENCE_BREAK = re.compile(r"[.!?]+")
WORD = re.compile(r"[^\W_]+(?:['’][^\W_]+)*")


def norm(vec):
    """Return the Euclidean norm of a sparse vector."""
    return math.sqrt(sum(value * value for value in vec.values()))


def cosine_similarity(vec1, vec2):
    """Return cosine similarity, or 0.0 if either vector has zero norm."""
    denominator = norm(vec1) * norm(vec2)
    if not denominator:
        return 0.0

    if len(vec1) > len(vec2):
        vec1, vec2 = vec2, vec1
    dot_product = sum(value * vec2.get(key, 0) for key, value in vec1.items())
    return dot_product / denominator


def build_semantic_descriptors(sentences):
    """Count how many sentences contain each pair of distinct words."""
    descriptors = {}
    for sentence in sentences:
        words = dict.fromkeys(sentence)
        for word in words:
            descriptors.setdefault(word, {})
        for first, second in combinations(words, 2):
            first_context = descriptors[first]
            second_context = descriptors[second]
            first_context[second] = first_context.get(second, 0) + 1
            second_context[first] = second_context.get(first, 0) + 1
    return descriptors


def _read_text(filename):
    """Read UTF-8 (optionally with a BOM) or a legacy Latin-1 file."""
    data = Path(filename).read_bytes()
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("latin-1")


def build_semantic_descriptors_from_files(filenames):
    """Tokenize text files and build descriptors from their sentences."""
    sentences = (
        WORD.findall(sentence)
        for filename in filenames
        for sentence in SENTENCE_BREAK.split(_read_text(filename).casefold())
    )
    return build_semantic_descriptors(sentences)


def most_similar_word(word, choices, semantic_descriptors, similarity_fn):
    """Return the highest-scoring known choice, breaking ties by input order.

    Return an empty string if the target or all choices are out of vocabulary.
    """
    target = semantic_descriptors.get(word)
    if target is None:
        return ""

    known_choices = (choice for choice in choices if choice in semantic_descriptors)
    return max(
        known_choices,
        key=lambda choice: similarity_fn(target, semantic_descriptors[choice]),
        default="",
    )


def run_similarity_test(filename, semantic_descriptors, similarity_fn):
    """Return percent correct for rows of target, expected answer, and choices."""
    correct = total = 0
    for line_number, line in enumerate(_read_text(filename).splitlines(), start=1):
        fields = line.split()
        if not fields:
            continue
        if len(fields) < 3:
            raise ValueError(f"{filename}:{line_number}: expected a target, answer, and choices")

        target, answer, *choices = fields
        guess = most_similar_word(target, choices, semantic_descriptors, similarity_fn)
        correct += guess == answer
        total += 1
    return 100.0 * correct / total if total else 0.0


def main(argv=None):
    """Run a query against the bundled example or a custom corpus."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("word", nargs="?", help="target word")
    parser.add_argument("choices", nargs="*", help="candidate words")
    parser.add_argument(
        "--corpus", action="append", type=Path, metavar="FILE",
        help="text corpus file (repeat for multiple files)",
    )
    args = parser.parse_args(argv)

    if args.word is None and args.corpus is None:
        word = "kitten"
        choices = ["cat", "rabbit", "train"]
        corpus = [Path(__file__).resolve().parent / "examples" / "corpus.txt"]
    else:
        if not (args.corpus and args.word and args.choices):
            parser.error("provide --corpus FILE, a target word, and at least one candidate")
        word = args.word.casefold()
        choices = [choice.casefold() for choice in args.choices]
        corpus = args.corpus

    try:
        descriptors = build_semantic_descriptors_from_files(corpus)
    except OSError as error:
        parser.error(str(error))

    target = descriptors.get(word)
    if target is None:
        parser.error(f"target word {word!r} is absent from the corpus")

    best = most_similar_word(word, choices, descriptors, cosine_similarity)
    print(f"Target word: {word}")
    for choice in choices:
        if choice in descriptors:
            score = cosine_similarity(target, descriptors[choice])
            print(f"  {choice}: {score:.3f}")
        else:
            print(f"  {choice}: absent from corpus")
    print(f"Best match: {best or 'none'}")


if __name__ == "__main__":
    main()
