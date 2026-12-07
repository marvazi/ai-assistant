from app.ai.embedding import embed, EmbeddingTaskType
from app.config import BASE_DIR
from app.db.session import SessionLocal
from app.repositories.chunks import add_chunk


def main():

    paths = sorted((BASE_DIR/ "data"/"docs").glob("*.md"))
    if not paths:
        raise ValueError(f"Документы не найдены в {BASE_DIR / 'data' / 'docs'}")
    texts = [path.read_text(encoding="utf-8") for path in paths]
    vectors = embed(texts,EmbeddingTaskType.RETRIEVAL_DOCUMENT)

    with SessionLocal.begin() as db:
        add_chunk(db,texts,vectors)


    print(f"Проиндексировано документов: {len(texts)}")

if __name__ == "__main__":
    main()