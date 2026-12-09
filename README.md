# Semantic Similarity Estimator

Rank candidate words by how similarly they’re used in a text corpus. This Python tool builds a context vector for each word from the sentences it appears in, then compares those vectors using cosine similarity.

## Demo

In the bundled corpus, *kitten* and *cat* both appear with *drinks milk* and *chases yarn*. Here’s what the estimator returns.

```console
$ python3 Semantic_similarity.py
Target word: kitten
  cat: 1.000
  rabbit: 0.309
  train: 0.204
Best match: cat
```

## Run it on your own text

Use Python 3.8 or later. The project uses only the standard library. From the repository root, pass one or more plain-text corpus files, followed by a target word and its candidates.

```sh
python3 Semantic_similarity.py --corpus examples/corpus.txt kitten cat rabbit train
```

Replace `examples/corpus.txt` with your own file. Repeat `--corpus FILE` to combine files. The CLI matches words case-insensitively and reports candidates missing from the corpus. If multiple candidates share the highest score, the first one listed wins.

## How it works

1. Split the corpus into sentences at periods, question marks, and exclamation marks.
2. For each pair of distinct words, count the sentences that contain both. Repeated words within one sentence count once.
3. Compare the target’s context vector with each candidate’s vector. For these nonnegative counts, a cosine score of 1 means the context vectors point in the same direction, while 0 means they share no context words. Empty context vectors also score 0.

Scores depend on the training text. Words can share a context even when they have different meanings, and common words such as *the* can contribute to a match.

## Evaluate a set of questions

Put one question per line in a text file. Each line contains the target, the expected answer, and the candidate list, with the expected answer included among the candidates. Use lowercase words with descriptors built from corpus files.

```text
kitten cat cat rabbit train
```

Save the row as `questions.txt` and run the evaluator from Python. It returns the percentage of questions answered correctly.

```python
from Semantic_similarity import (
    build_semantic_descriptors_from_files,
    cosine_similarity,
    run_similarity_test,
)

descriptors = build_semantic_descriptors_from_files(["examples/corpus.txt"])
accuracy = run_similarity_test("questions.txt", descriptors, cosine_similarity)
print(f"{accuracy:.1f}% correct")
```

Based on semantic similarity starter code by Michael Guerzhoy.
