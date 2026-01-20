from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
from sqlalchemy import create_engine, text, event
import sqlite3
import json


DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:////app/encyclopedia.db')
engine = create_engine(DATABASE_URL)

# Для SQLite: убедимся что UTF-8 используется правильно
if engine.dialect.name == 'sqlite':
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_conn, connection_record):
        if isinstance(dbapi_conn, sqlite3.Connection):
            dbapi_conn.execute('PRAGMA encoding="UTF-8"')

IS_SQLITE = engine.dialect.name == 'sqlite'

app = FastAPI(title="Encyclopedia Catalog API")

# CORS для фронтенда
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get('/')
def index():
    return {"message": "Encyclopedia API", "endpoints": ["/search", "/product/{id}", "/genres"]}


@app.get('/genres')
def genres():
    """Получить все уникальные жанры"""
    with engine.begin() as conn:
        rows = conn.execute(text(
            "SELECT DISTINCT genre FROM products WHERE genre IS NOT NULL AND genre != '' ORDER BY genre"
        )).fetchall()
    genres_list = [row[0] for row in rows]
    # Явно вернем JSON с правильной кодировкой
    return JSONResponse(
        content={'genres': genres_list},
        media_type="application/json; charset=utf-8"
    )


@app.get('/search')
def search(
    q: str = Query("", min_length=0),
    genre: str = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100)
):
    pattern = f"%{q}%" if q else "%"
    offset = (page - 1) * limit
    
    if IS_SQLITE:
        where_clause = "(LOWER(p.canonical_name) LIKE LOWER(:pattern) OR LOWER(COALESCE(p.description,'')) LIKE LOWER(:pattern))"
        if genre:
            where_clause += " AND p.genre = :genre"
        count_query = text(
            f"""
            SELECT COUNT(*) FROM products p
            WHERE {where_clause}
            """
        )
        query = text(
            f"""
            SELECT p.id, p.canonical_name, p.description, p.authors, p.publisher, p.year, p.genre
            FROM products p
            WHERE {where_clause}
            ORDER BY p.canonical_name
            LIMIT :limit OFFSET :offset
            """
        )
    else:
        where_clause = "(p.canonical_name ILIKE :pattern OR COALESCE(p.description,'') ILIKE :pattern)"
        if genre:
            where_clause += " AND p.genre = :genre"
        count_query = text(
            f"""
            SELECT COUNT(*) FROM products p
            WHERE {where_clause}
            """
        )
        query = text(
            f"""
            SELECT p.id, p.canonical_name, p.description, p.authors, p.publisher, p.year, p.genre
            FROM products p
            WHERE {where_clause}
            ORDER BY p.canonical_name
            LIMIT :limit OFFSET :offset
            """
        )
    
    with engine.begin() as conn:
        params = {"pattern": pattern, "limit": limit, "offset": offset}
        if genre:
            params["genre"] = genre
        total = conn.execute(count_query, params).scalar()
        rows = conn.execute(query, params).mappings().all()
    
    result_data = {
        'results': [dict(r) for r in rows],
        'total': total,
        'page': page,
        'limit': limit,
        'total_pages': (total + limit - 1) // limit
    }
    return JSONResponse(
        content=result_data,
        media_type="application/json; charset=utf-8"
    )


@app.get('/product/{pid}')
def product(pid: int):
    with engine.begin() as conn:
        p = conn.execute(text("SELECT * FROM products WHERE id=:pid"), {'pid': pid}).mappings().first()
        if not p:
            raise HTTPException(status_code=404, detail='Product not found')
        offers = conn.execute(text("SELECT * FROM offers WHERE product_id=:pid ORDER BY id"), {'pid': pid}).mappings().all()
        attrs = conn.execute(text("SELECT attribute_name, attribute_value FROM attributes WHERE product_id=:pid"), {'pid': pid}).mappings().all()
    product_data = {'product': dict(p) if p else None, 'offers': [dict(o) for o in offers], 'attributes': [dict(a) for a in attrs]}
    return JSONResponse(
        content=product_data,
        media_type="application/json; charset=utf-8"
    )
