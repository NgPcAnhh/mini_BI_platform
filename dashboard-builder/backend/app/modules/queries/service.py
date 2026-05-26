import uuid
import asyncpg
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.query import Query
from app.models.data_source import DataSource
from app.modules.queries.schemas import QueryCreate, QueryUpdate, QueryPreviewRequest, QueryPreviewResponse
from app.modules.data_sources.service import decrypt_password

async def validate_sql(sql_text: str) -> bool:
    # Basic MVP validation
    forbidden_keywords = [
        'insert', 'update', 'delete', 'drop', 'alter', 'truncate', 
        'create', 'grant', 'revoke', 'call', 'exec', 'merge'
    ]
    sql_lower = sql_text.lower()
    for keyword in forbidden_keywords:
        if keyword in sql_lower:
            # simple check, a real parser is better
            return False
    return True

async def execute_preview(db: AsyncSession, req: QueryPreviewRequest) -> QueryPreviewResponse:
    if not await validate_sql(req.sql_text):
        return QueryPreviewResponse(columns=[], rows=[], error="SQL not allowed. Only SELECT is permitted.")
        
    ds = await db.get(DataSource, req.data_source_id)
    if not ds:
        return QueryPreviewResponse(columns=[], rows=[], error="Data source not found")
        
    if ds.type == 'postgres':
        try:
            password = decrypt_password(ds.encrypted_password) if ds.encrypted_password else None
            conn = await asyncpg.connect(
                user=ds.username,
                password=password,
                database=req.database or ds.database_name,
                host=ds.host,
                port=ds.port or 5432,
                timeout=15
            )
            
            if req.schema_name:
                safe_schema = req.schema_name.replace('"', '""')
                await conn.execute(f'SET search_path TO "{safe_schema}"')
            
            limit = min(req.limit or 100, 100000)
            wrapped_sql = f"SELECT * FROM ({req.sql_text}) AS subquery LIMIT {limit}"
            stmt = await conn.prepare(wrapped_sql)
            records = await stmt.fetch()
            
            if not records:
                columns = []
                rows = []
            else:
                columns = [{"name": key, "type": "string"} for key in records[0].keys()]
                rows = [dict(record) for record in records]
                
            await conn.close()
            return QueryPreviewResponse(columns=columns, rows=rows)
        except Exception as e:
            return QueryPreviewResponse(columns=[], rows=[], error=str(e))
            
    return QueryPreviewResponse(columns=[], rows=[], error="Unsupported data source type")

async def create_query(db: AsyncSession, query_in: QueryCreate):
    if not await validate_sql(query_in.sql_text):
        raise ValueError("SQL contains forbidden keywords")
        
    db_obj = Query(
        workspace_id=query_in.workspace_id,
        data_source_id=query_in.data_source_id,
        name=query_in.name,
        description=query_in.description,
        sql_text=query_in.sql_text,
        database_name=query_in.database_name,
        schema_name=query_in.schema_name
    )
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj

async def update_query(db: AsyncSession, query_id: uuid.UUID, query_in: QueryUpdate):
    db_obj = await db.get(Query, query_id)
    if not db_obj:
        return None
        
    if query_in.sql_text and not await validate_sql(query_in.sql_text):
        raise ValueError("SQL contains forbidden keywords")
        
    update_data = query_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_obj, field, value)
        
    await db.commit()
    await db.refresh(db_obj)
    return db_obj

async def get_queries(db: AsyncSession, workspace_id: uuid.UUID):
    query = select(Query).where(Query.workspace_id == workspace_id)
    result = await db.execute(query)
    return result.scalars().all()
