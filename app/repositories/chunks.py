from sqlalchemy import select
from sqlalchemy.orm import  Session
from app.db.models import Chunk


def search(db:Session, vector:list[float],top_k:int=3):
    distance = Chunk.embedding.cosine_distance(vector)
    stmt = (select(Chunk.id, Chunk.content, distance).
            order_by(distance).
            limit(top_k))
    return db.execute(stmt).all()

def add_chunk(
    db: Session,
    texts: list[str],
    vectors: list[list[float]],
):
    chunks = [
        Chunk(content=text, embedding=vector)
        for text, vector in zip(texts, vectors)
    ]
    db.add_all(chunks)


