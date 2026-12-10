from __future__ import annotations

import os
from typing import Any

from psycopg import sql
from psycopg.rows import dict_row

from api import crud

TABLE_NAME = "poc_chunks"


def _schema_name() -> str:
    schema = os.environ.get("DB_SCHEMA", "").strip()
    if not schema:
        raise RuntimeError("DB_SCHEMA is not set")
    return schema


def db_backend() -> str:
    if os.environ.get("DB_HOST") and os.environ.get("DB_SCHEMA"):
        return "postgres"
    return "supabase"


def get_connection():
    conn = crud.get_connection()
    with conn.cursor() as cur:
        cur.execute(
            sql.SQL("SET search_path TO {}, public, extensions").format(
                sql.Identifier(_schema_name())
            )
        )
    conn.commit()
    return conn


def get_table(table_name: str = TABLE_NAME) -> sql.Composed:
    return sql.SQL("{}.{}").format(
        sql.Identifier(_schema_name()),
        sql.Identifier(table_name),
    )


def _format_vector(emb: Any) -> str | None:
    if emb is None:
        return None
    if isinstance(emb, str):
        return emb
    return "[" + ",".join(f"{float(x):.10f}" for x in emb) + "]"


def upsert_chunks(batch: list[dict[str, Any]]) -> None:
    if not batch:
        return

    table = get_table(TABLE_NAME)
    query = sql.SQL(
        """
        INSERT INTO {} (id, source, page, content, embedding)
        VALUES (%s, %s, %s, %s, %s::extensions.vector)
        ON CONFLICT (id) DO UPDATE SET
            source = EXCLUDED.source,
            page = EXCLUDED.page,
            content = EXCLUDED.content,
            embedding = EXCLUDED.embedding
        """
    ).format(table)

    with get_connection() as conn:
        with conn.cursor() as cur:
            for item in batch:
                cur.execute(
                    query,
                    (
                        item["id"],
                        item["source"],
                        int(item["page"]),
                        item["content"],
                        _format_vector(item["embedding"]),
                    ),
                )
        conn.commit()


def search_chunks(query_embedding: list[float], top_k: int = 4) -> list[dict[str, Any]]:
    vec_str = _format_vector(query_embedding)
    table = get_table(TABLE_NAME)
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                sql.SQL(
                    """
                    SELECT id, source, page, content,
                           1 - (embedding <=> %s::extensions.vector) AS similarity
                    FROM {}
                    ORDER BY embedding <=> %s::extensions.vector
                    LIMIT %s
                    """
                ).format(table),
                (vec_str, vec_str, max(1, min(int(top_k), 10))),
            )
            return list(cur.fetchall())
