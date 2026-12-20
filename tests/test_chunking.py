import pytest

from ledgerlens.rag.chunking import chunk_text


@pytest.mark.parametrize(
    ("chunk_size", "overlap"),
    [
        # chunk_size inválido
        (0, 0),
        (-1, 0),
        # overlap inválido (negativo)
        (500, -1),
        # overlap >= chunk_size (generaría bucle infinito o chunks vacíos)
        (500, 500),
        (500, 600),
    ],
)
def test_chunk_text_value_errors(chunk_size: int, overlap: int) -> None:
    with pytest.raises(ValueError):
        chunk_text(text="dummy text", chunk_size=chunk_size, overlap=overlap)


def test_text_less_than_chunk_size() -> None:
    result = chunk_text(text="dummy text short")

    assert len(result) == 1


@pytest.mark.parametrize(
    ("text", "chunk_size", "overlap"),
    [
        ("Extra largue dummy text", 13, 5),
        ("Extra largue dummy text and lorem impsum", 20, 10),
        ("largue dummy text", 5, 3),
    ],
)
def test_text_with_overlap(text: str, chunk_size: int, overlap: int) -> None:
    result = chunk_text(text=text, chunk_size=chunk_size, overlap=overlap)

    assert len(result) > 1
    assert result[0][chunk_size - overlap :].strip() == result[1][:overlap].strip()
