import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.chart import Chart
from app.models.dashboard import DashboardItem
from app.modules.charts.schemas import ChartCreate

async def create_chart(db: AsyncSession, chart_in: ChartCreate):
    db_obj = Chart(
        workspace_id=chart_in.workspace_id,
        dataset_id=chart_in.dataset_id,
        name=chart_in.name,
        description=chart_in.description,
        chart_type=chart_in.chart_type,
        encodings=chart_in.encodings,
        echarts_option=chart_in.echarts_option,
        transform_config=chart_in.transform_config
    )
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj

async def get_charts(db: AsyncSession, workspace_id: uuid.UUID):
    query = select(Chart).where(Chart.workspace_id == workspace_id)
    result = await db.execute(query)
    return result.scalars().all()

async def update_chart(db: AsyncSession, chart_id: uuid.UUID, chart_in: ChartCreate):
    chart = await db.get(Chart, chart_id)
    if not chart:
        return None
    chart.name = chart_in.name
    chart.description = chart_in.description
    chart.dataset_id = chart_in.dataset_id
    chart.chart_type = chart_in.chart_type
    chart.encodings = chart_in.encodings
    chart.echarts_option = chart_in.echarts_option
    chart.transform_config = chart_in.transform_config
    
    await db.commit()
    await db.refresh(chart)
    return chart

async def delete_chart(db: AsyncSession, chart_id: uuid.UUID) -> bool:
    # First delete referencing dashboard items to avoid FK violations
    query = select(DashboardItem).where(DashboardItem.chart_id == chart_id)
    result = await db.execute(query)
    items = result.scalars().all()
    for item in items:
        await db.delete(item)
        
    chart = await db.get(Chart, chart_id)
    if not chart:
        return False
    await db.delete(chart)
    await db.commit()
    return True
