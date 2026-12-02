# Tiktoken byte budget

This standalone Python example selects whole documents under a byte budget using
the public `tiktoken.Encoding` API. It uses 256 synthetic byte ranks and no
special tokens. Each UTF-8 byte costs one token in this toy encoding. Use the
results to explore budgeting and input validation. Model token counts and prices
require a model-specific encoding and pricing information.

`plan_documents` visits documents in input order. It skips a document that does
not fit and continues with the remaining documents. Empty text costs zero.
The planner validates the entire input and raises `ValueError` for invalid
budgets, duplicate IDs, or invalid text.

Use Python 3.11 and install the pinned dependency from PyPI. Then run the
demo and offline checks in the same environment.

```sh
python -m pip install -r requirements.txt
python -B budget.py
python -B run_checks.py
```

The checks cover Unicode byte counts, document order and validation. The runner
also verifies that the Unicode budget test detects a temporary change from
token counting to character counting.

The runtime dependency is the tiktoken 0.14.0 release. The study referenced
[openai/tiktoken at 4e71bbe](https://github.com/openai/tiktoken/tree/4e71bbe0c078468e00fefbf94b39849389f346e5).
See [tiktoken's MIT license](https://github.com/openai/tiktoken/blob/4e71bbe0c078468e00fefbf94b39849389f346e5/LICENSE)
and the accompanying dependency notice.
