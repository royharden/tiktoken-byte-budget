"""Ordered token budgeting using a byte-only toy encoding, never a model estimate."""

from dataclasses import dataclass

from tiktoken import Encoding


def toy_encoding() -> Encoding:
    return Encoding(
        name="byte-only-toy",
        pat_str=r"(?s).+",
        mergeable_ranks={bytes([i]): i for i in range(256)},
        special_tokens={},
    )


@dataclass(frozen=True)
class Document:
    id: str
    text: str


@dataclass(frozen=True)
class Plan:
    included: tuple[str, ...]
    rejected: tuple[str, ...]
    total_tokens: int
    budget: int


def plan_documents(documents: list[Document] | tuple[Document, ...], budget: int) -> Plan:
    """Keep each document that fits remaining budget, preserving input order.

    A rejected document does not stop later documents from being considered.
    Validate the entire collection before tokenizing or returning any result.
    """
    if type(budget) is not int or budget < 0:
        raise ValueError("budget must be a nonnegative integer (bool is invalid)")
    if not isinstance(documents, (list, tuple)):
        raise ValueError("documents must be a list or tuple of Document objects")
    documents = tuple(documents)
    seen = set()
    for document in documents:
        if not isinstance(document, Document):
            raise ValueError("each document must be a Document")
        if not isinstance(document.id, str) or not isinstance(document.text, str):
            raise ValueError("document IDs and text must be strings")
        if document.id in seen:
            raise ValueError("duplicate document ID")
        seen.add(document.id)
        try:
            document.text.encode("utf-8")
        except UnicodeEncodeError as error:
            raise ValueError("document text must be valid UTF-8") from error

    encoding = toy_encoding()
    included, rejected = [], []
    total = 0
    for document in documents:
        count = len(encoding.encode(document.text))
        if total + count <= budget:
            included.append(document.id)
            total += count
        else:
            rejected.append(document.id)
    return Plan(tuple(included), tuple(rejected), total, budget)


if __name__ == "__main__":
    print("Byte-only toy encoding; not a model or price estimate.")
    docs = [Document("A", "A"), Document("B", chr(0xE9))]
    for limit in (2, 3):
        print(plan_documents(docs, limit))
