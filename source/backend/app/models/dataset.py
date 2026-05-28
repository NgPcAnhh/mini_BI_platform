import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, ForeignKey, Text
from sqlalchemy import JSON, Uuid as UUID
from app.models.base import BaseModel

class Dataset(BaseModel):
    __tablename__ = "datasets"

    workspace_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    query_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("queries.id"), nullable=True)
    data_source_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("data_sources.id"), nullable=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    columns_schema: Mapped[dict] = mapped_column(JSON, nullable=False, default=[])
    refresh_mode: Mapped[str] = mapped_column(String, nullable=False, default='live')
    cache_ttl_seconds: Mapped[int] = mapped_column(Integer, nullable=True, default=300)
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=True)

    query = relationship("Query")
    data_source = relationship("DataSource")
