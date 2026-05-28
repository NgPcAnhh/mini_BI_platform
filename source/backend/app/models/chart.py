import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey, Text
from sqlalchemy import JSON, Uuid as UUID
from app.models.base import BaseModel

class Chart(BaseModel):
    __tablename__ = "charts"

    workspace_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    dataset_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("datasets.id"), nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    chart_type: Mapped[str] = mapped_column(String, nullable=False)
    encodings: Mapped[dict] = mapped_column(JSON, nullable=False, default={})
    echarts_option: Mapped[dict] = mapped_column(JSON, nullable=False, default={})
    transform_config: Mapped[dict] = mapped_column(JSON, nullable=True, default={})
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=True)

    dataset = relationship("Dataset")
