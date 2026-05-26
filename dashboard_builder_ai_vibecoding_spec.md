# Dashboard Builder — AI Vibe Coding Specification

## 1. Mục tiêu

Xây dựng một module **Dashboard Builder** cho hệ thống phân tích dữ liệu sử dụng:

- **Backend:** FastAPI
- **Frontend:** Next.js
- **Chart engine:** Apache ECharts
- **Metadata database:** PostgreSQL
- **Cache / job state:** Redis
- **Async worker:** Celery, RQ hoặc Arq

Module cho phép người dùng:

1. Kết nối tới database nguồn.
2. Viết query hoặc dùng query builder để tạo dataset.
3. Lưu trữ query, dataset, chart, dashboard.
4. Xây dựng chart từ dataset bằng ECharts.
5. Kéo thả chart vào dashboard.
6. Lưu, chỉnh sửa, publish và chia sẻ dashboard.

---

## 2. Nguyên tắc thiết kế chính

### 2.1. Tách rõ các tầng dữ liệu

Kiến trúc logic:

```text
Data Source
    ↓
Query
    ↓
Dataset
    ↓
Chart
    ↓
Dashboard
```

Ý nghĩa:

- **Data Source:** thông tin kết nối đến database nguồn.
- **Query:** câu SQL hoặc config query builder.
- **Dataset:** định nghĩa dữ liệu có thể tái sử dụng, thường được sinh từ query.
- **Chart:** cấu hình hiển thị dataset bằng ECharts.
- **Dashboard:** layout chứa nhiều chart, filter, theme và quyền truy cập.

### 2.2. Không lưu chart dưới dạng JavaScript code tự do

Không nên lưu raw JS như:

```js
function renderChart() {
  // arbitrary code
}
```

Thay vào đó, lưu chart dưới dạng **JSON config**:

```json
{
  "chartType": "bar",
  "datasetId": "uuid",
  "encodings": {
    "x": "month",
    "y": "revenue",
    "series": "region"
  },
  "echartsOption": {
    "xAxis": { "type": "category" },
    "yAxis": { "type": "value" },
    "series": [{ "type": "bar" }]
  }
}
```

Lý do:

- An toàn hơn.
- Dễ validate.
- Dễ migrate version.
- Dễ tạo UI no-code.
- Dễ render bằng ECharts.

### 2.3. Dataset definition khác dataset result

Dataset nên là **định nghĩa dữ liệu**, không phải lúc nào cũng là dữ liệu đã query ra.

Ví dụ:

```text
Dataset Definition:
- id
- name
- query_id
- columns_schema
- refresh_mode
- cache_ttl_seconds

Dataset Result:
- rows
- columns
- generated_at
- cache_key
```

Dataset có thể chạy theo các mode:

| Mode | Ý nghĩa |
|---|---|
| `live` | Mỗi lần mở dashboard thì query trực tiếp |
| `cache` | Query được cache theo TTL |
| `snapshot` | Lưu bản dữ liệu cố định |

MVP nên hỗ trợ `live` và `cache` trước.

---

## 3. Kiến trúc hệ thống

```text
Next.js Frontend
  ├─ Data Source Manager
  ├─ Query Editor
  ├─ Dataset Explorer
  ├─ Chart Builder
  ├─ Dashboard Builder
  └─ Dashboard Viewer

FastAPI Backend
  ├─ Auth / RBAC Service
  ├─ Data Source Service
  ├─ Query Validation Service
  ├─ Query Execution Service
  ├─ Dataset Service
  ├─ Chart Service
  ├─ Dashboard Service
  ├─ Cache Service
  └─ Job Service

Storage
  ├─ PostgreSQL: metadata
  ├─ Redis: cache, lock, job state
  ├─ Object Storage: snapshot/export nếu cần
  └─ External Databases: dữ liệu nguồn của khách hàng
```

---

## 4. Backend FastAPI — Module đề xuất

Cấu trúc thư mục:

```text
backend/
  app/
    main.py
    core/
      config.py
      security.py
      database.py
      encryption.py
      permissions.py
    modules/
      auth/
      data_sources/
      queries/
      datasets/
      charts/
      dashboards/
      cache/
      jobs/
    workers/
      celery_app.py
      tasks.py
    common/
      pagination.py
      exceptions.py
      response.py
```

---

## 5. Database schema đề xuất

### 5.1. Workspaces

```sql
CREATE TABLE workspaces (
  id UUID PRIMARY KEY,
  name TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT now(),
  updated_at TIMESTAMP NOT NULL DEFAULT now()
);
```

### 5.2. Data sources

```sql
CREATE TABLE data_sources (
  id UUID PRIMARY KEY,
  workspace_id UUID NOT NULL REFERENCES workspaces(id),
  name TEXT NOT NULL,
  type TEXT NOT NULL,
  host TEXT,
  port INTEGER,
  database_name TEXT,
  username TEXT,
  encrypted_password TEXT,
  ssl_config JSONB,
  extra_config JSONB,
  created_by UUID,
  created_at TIMESTAMP NOT NULL DEFAULT now(),
  updated_at TIMESTAMP NOT NULL DEFAULT now()
);
```

Yêu cầu:

- Password phải mã hóa.
- Không trả password ra frontend.
- Datasource user nên là read-only.
- Có API test connection.

### 5.3. Queries

```sql
CREATE TABLE queries (
  id UUID PRIMARY KEY,
  workspace_id UUID NOT NULL REFERENCES workspaces(id),
  data_source_id UUID NOT NULL REFERENCES data_sources(id),
  name TEXT NOT NULL,
  description TEXT,
  sql_text TEXT NOT NULL,
  parameters_schema JSONB DEFAULT '[]'::jsonb,
  version INTEGER NOT NULL DEFAULT 1,
  status TEXT NOT NULL DEFAULT 'active',
  created_by UUID,
  created_at TIMESTAMP NOT NULL DEFAULT now(),
  updated_at TIMESTAMP NOT NULL DEFAULT now()
);
```

### 5.4. Datasets

```sql
CREATE TABLE datasets (
  id UUID PRIMARY KEY,
  workspace_id UUID NOT NULL REFERENCES workspaces(id),
  query_id UUID REFERENCES queries(id),
  data_source_id UUID REFERENCES data_sources(id),
  name TEXT NOT NULL,
  description TEXT,
  columns_schema JSONB NOT NULL DEFAULT '[]'::jsonb,
  refresh_mode TEXT NOT NULL DEFAULT 'live',
  cache_ttl_seconds INTEGER DEFAULT 300,
  created_by UUID,
  created_at TIMESTAMP NOT NULL DEFAULT now(),
  updated_at TIMESTAMP NOT NULL DEFAULT now()
);
```

Ví dụ `columns_schema`:

```json
[
  {
    "name": "month",
    "dataType": "string",
    "semanticType": "dimension",
    "displayName": "Month",
    "isFilterable": true,
    "isGroupable": true
  },
  {
    "name": "revenue",
    "dataType": "number",
    "semanticType": "measure",
    "displayName": "Revenue",
    "format": "currency"
  }
]
```

### 5.5. Charts

```sql
CREATE TABLE charts (
  id UUID PRIMARY KEY,
  workspace_id UUID NOT NULL REFERENCES workspaces(id),
  dataset_id UUID NOT NULL REFERENCES datasets(id),
  name TEXT NOT NULL,
  description TEXT,
  chart_type TEXT NOT NULL,
  encodings JSONB NOT NULL DEFAULT '{}'::jsonb,
  echarts_option JSONB NOT NULL DEFAULT '{}'::jsonb,
  transform_config JSONB DEFAULT '{}'::jsonb,
  created_by UUID,
  created_at TIMESTAMP NOT NULL DEFAULT now(),
  updated_at TIMESTAMP NOT NULL DEFAULT now()
);
```

Ví dụ `encodings`:

```json
{
  "x": "month",
  "y": "revenue",
  "series": "region",
  "filters": [
    {
      "field": "year",
      "operator": "=",
      "value": 2026
    }
  ]
}
```

### 5.6. Dashboards

```sql
CREATE TABLE dashboards (
  id UUID PRIMARY KEY,
  workspace_id UUID NOT NULL REFERENCES workspaces(id),
  name TEXT NOT NULL,
  description TEXT,
  status TEXT NOT NULL DEFAULT 'draft',
  global_filters JSONB DEFAULT '[]'::jsonb,
  theme_config JSONB DEFAULT '{}'::jsonb,
  created_by UUID,
  published_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT now(),
  updated_at TIMESTAMP NOT NULL DEFAULT now()
);
```

### 5.7. Dashboard items

```sql
CREATE TABLE dashboard_items (
  id UUID PRIMARY KEY,
  dashboard_id UUID NOT NULL REFERENCES dashboards(id) ON DELETE CASCADE,
  chart_id UUID NOT NULL REFERENCES charts(id),
  x INTEGER NOT NULL,
  y INTEGER NOT NULL,
  w INTEGER NOT NULL,
  h INTEGER NOT NULL,
  config JSONB DEFAULT '{}'::jsonb,
  created_at TIMESTAMP NOT NULL DEFAULT now(),
  updated_at TIMESTAMP NOT NULL DEFAULT now()
);
```

### 5.8. Dashboard versions

```sql
CREATE TABLE dashboard_versions (
  id UUID PRIMARY KEY,
  dashboard_id UUID NOT NULL REFERENCES dashboards(id) ON DELETE CASCADE,
  version_number INTEGER NOT NULL,
  layout_json JSONB NOT NULL,
  filters_json JSONB DEFAULT '[]'::jsonb,
  theme_json JSONB DEFAULT '{}'::jsonb,
  created_by UUID,
  created_at TIMESTAMP NOT NULL DEFAULT now()
);
```

### 5.9. Audit logs

```sql
CREATE TABLE audit_logs (
  id UUID PRIMARY KEY,
  workspace_id UUID,
  actor_id UUID,
  action TEXT NOT NULL,
  entity_type TEXT NOT NULL,
  entity_id UUID,
  metadata JSONB DEFAULT '{}'::jsonb,
  created_at TIMESTAMP NOT NULL DEFAULT now()
);
```

---

## 6. API contract đề xuất

### 6.1. Data Sources

```http
POST   /api/data-sources
GET    /api/data-sources
GET    /api/data-sources/{id}
PUT    /api/data-sources/{id}
DELETE /api/data-sources/{id}
POST   /api/data-sources/{id}/test
GET    /api/data-sources/{id}/schema
```

### 6.2. Queries

```http
POST   /api/queries
GET    /api/queries
GET    /api/queries/{id}
PUT    /api/queries/{id}
DELETE /api/queries/{id}
POST   /api/queries/validate
POST   /api/queries/preview
POST   /api/queries/{id}/execute
```

### 6.3. Datasets

```http
POST   /api/datasets
GET    /api/datasets
GET    /api/datasets/{id}
PUT    /api/datasets/{id}
DELETE /api/datasets/{id}
GET    /api/datasets/{id}/columns
POST   /api/datasets/{id}/preview
POST   /api/datasets/{id}/refresh
```

### 6.4. Charts

```http
POST   /api/charts
GET    /api/charts
GET    /api/charts/{id}
PUT    /api/charts/{id}
DELETE /api/charts/{id}
POST   /api/charts/{id}/preview
```

### 6.5. Dashboards

```http
POST   /api/dashboards
GET    /api/dashboards
GET    /api/dashboards/{id}
PUT    /api/dashboards/{id}
DELETE /api/dashboards/{id}
POST   /api/dashboards/{id}/publish
GET    /api/dashboards/{id}/data
POST   /api/dashboards/{id}/duplicate
```

---

## 7. Query execution rules

### 7.1. Chỉ cho phép SELECT

MVP bắt buộc chặn các keyword nguy hiểm:

```text
INSERT
UPDATE
DELETE
DROP
ALTER
TRUNCATE
CREATE
GRANT
REVOKE
CALL
EXEC
MERGE
```

Nên parse SQL bằng thư viện thay vì regex đơn giản nếu có thể.

### 7.2. Tự động limit

Nếu query không có limit, backend tự bọc lại:

```sql
SELECT * FROM (
  -- user query
) AS subquery
LIMIT 1000;
```

### 7.3. Timeout

Mỗi query phải có timeout.

Ví dụ:

```text
preview timeout: 15s
chart timeout: 30s
export timeout: 120s
```

### 7.4. Parameterized query

Không nối string trực tiếp.

Ví dụ parameter schema:

```json
[
  {
    "name": "start_date",
    "type": "date",
    "required": true
  },
  {
    "name": "region",
    "type": "string",
    "required": false
  }
]
```

Frontend gửi:

```json
{
  "parameters": {
    "start_date": "2026-01-01",
    "region": "APAC"
  }
}
```

---

## 8. Cache strategy

### 8.1. Cache key

Cache key nên gồm:

```text
dataset_id
query_version
parameters
user_permission_scope
workspace_id
```

Ví dụ:

```text
dataset:{dataset_id}:v{query_version}:{hash(parameters)}:{user_scope}
```

### 8.2. Dashboard data loading

Không nên để mỗi chart tự gọi API riêng nếu dashboard có nhiều chart.

Nên có batch endpoint:

```http
GET /api/dashboards/{id}/data
```

Backend xử lý:

```text
1. Load dashboard items
2. Group chart theo dataset_id
3. Check Redis cache
4. Execute missing datasets
5. Build chart data response
6. Return toàn bộ data cho dashboard
```

Response mẫu:

```json
{
  "dashboardId": "uuid",
  "generatedAt": "2026-05-26T10:00:00Z",
  "charts": [
    {
      "chartId": "uuid",
      "datasetId": "uuid",
      "columns": ["month", "revenue"],
      "rows": [
        { "month": "Jan", "revenue": 12000 },
        { "month": "Feb", "revenue": 18000 }
      ]
    }
  ]
}
```

---

## 9. ECharts rendering pattern

### 9.1. Backend trả chart config

Chart object:

```json
{
  "id": "chart_uuid",
  "name": "Revenue by Month",
  "chartType": "bar",
  "encodings": {
    "x": "month",
    "y": "revenue"
  },
  "echartsOption": {
    "tooltip": { "trigger": "axis" },
    "xAxis": { "type": "category" },
    "yAxis": { "type": "value" },
    "series": [{ "type": "bar" }]
  }
}
```

### 9.2. Frontend merge data vào option

```ts
function buildEchartsOption(chartConfig, rows) {
  return {
    ...chartConfig.echartsOption,
    dataset: {
      source: rows
    },
    series: chartConfig.echartsOption.series.map((seriesItem) => ({
      ...seriesItem,
      encode: {
        x: chartConfig.encodings.x,
        y: chartConfig.encodings.y,
        seriesName: chartConfig.encodings.series
      }
    }))
  };
}
```

---

## 10. Frontend Next.js structure

```text
frontend/
  app/
    dashboard/
      page.tsx
      [id]/
        page.tsx
        edit/
          page.tsx
    datasets/
      page.tsx
      [id]/page.tsx
    charts/
      page.tsx
      [id]/page.tsx
  features/
    data-sources/
    query-editor/
    datasets/
    chart-builder/
    dashboard-builder/
    dashboard-viewer/
  components/
    charts/
      EChartRenderer.tsx
      ChartPreview.tsx
    dashboard/
      DashboardGrid.tsx
      DashboardItem.tsx
      DashboardToolbar.tsx
    query/
      SqlEditor.tsx
      QueryResultTable.tsx
    ui/
  lib/
    api-client.ts
    auth.ts
    echarts.ts
    permissions.ts
```

---

## 11. Các màn hình cần xây

### 11.1. Data Source Manager

Chức năng:

- List data sources.
- Create/edit/delete datasource.
- Test connection.
- Browse schema: tables, columns, types.

### 11.2. Query Editor

Chức năng:

- Chọn datasource.
- Viết SQL.
- Validate SQL.
- Preview result.
- Save query.
- Create dataset from query.

UI đề xuất:

```text
Left: schema browser
Center: SQL editor
Bottom: result preview / errors
Right: query settings
```

### 11.3. Dataset Explorer

Chức năng:

- List datasets.
- Preview dataset.
- Xem columns schema.
- Chỉnh semantic type: dimension / measure / time.
- Refresh dataset.
- Create chart from dataset.

### 11.4. Chart Builder

Chức năng:

- Chọn dataset.
- Chọn chart type.
- Map fields: x, y, series, filter.
- Preview chart.
- Edit basic style.
- Advanced mode: edit raw ECharts JSON.
- Save chart.

### 11.5. Dashboard Builder

Chức năng:

- Create dashboard.
- Add existing chart.
- Drag/drop/resize chart.
- Configure chart title.
- Global filters.
- Theme setting.
- Save draft.
- Publish.

### 11.6. Dashboard Viewer

Chức năng:

- View published dashboard.
- Apply filters.
- Refresh data.
- Export CSV/PNG/PDF nếu cần.
- Share/embed nếu cần.

---

## 12. Permission model

### 12.1. Roles

```text
Admin
Editor
Viewer
```

### 12.2. Permission rules

Admin:

- Quản lý datasource.
- Quản lý users.
- Full access dashboard/dataset/chart/query.

Editor:

- Tạo query.
- Tạo dataset.
- Tạo chart.
- Tạo dashboard.
- Không xem credential datasource.

Viewer:

- Chỉ xem dashboard được share.
- Không xem SQL nếu không có quyền.
- Không chạy query raw.

### 12.3. Public dashboard

Nếu có public dashboard:

- Không chạy query bằng quyền admin trực tiếp.
- Nên dùng signed token.
- Nên dùng cache hoặc snapshot.
- Không expose SQL.

---

## 13. Job worker

Các tác vụ nên chạy async:

- Refresh dataset.
- Export dashboard PDF.
- Query lớn.
- Schedule report.
- Send email report.

Task mẫu:

```text
refresh_dataset(dataset_id, parameters)
export_dashboard_pdf(dashboard_id)
run_query_job(query_id, parameters)
```

Job table nếu cần:

```sql
CREATE TABLE jobs (
  id UUID PRIMARY KEY,
  workspace_id UUID,
  type TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending',
  payload JSONB DEFAULT '{}'::jsonb,
  result JSONB DEFAULT '{}'::jsonb,
  error TEXT,
  created_by UUID,
  created_at TIMESTAMP NOT NULL DEFAULT now(),
  started_at TIMESTAMP,
  finished_at TIMESTAMP
);
```

---

## 14. Validation checklist

### 14.1. Query validation

- [ ] Chỉ cho phép SELECT.
- [ ] Chặn DDL/DML keywords.
- [ ] Có timeout.
- [ ] Có max rows.
- [ ] Có max result size.
- [ ] Có audit log.
- [ ] Không expose credential.

### 14.2. Dataset validation

- [ ] Dataset phải có query hoặc source hợp lệ.
- [ ] Columns schema được infer sau preview.
- [ ] Column name không trùng.
- [ ] Semantic type hợp lệ.
- [ ] Cache TTL hợp lệ.

### 14.3. Chart validation

- [ ] Chart phải có dataset.
- [ ] Field trong encoding phải tồn tại trong dataset.
- [ ] Chart type hợp lệ.
- [ ] ECharts option là JSON hợp lệ.
- [ ] Không cho inject function JS trong option nếu dùng raw JSON mode.

### 14.4. Dashboard validation

- [ ] Dashboard item phải có chart hợp lệ.
- [ ] Layout x/y/w/h hợp lệ.
- [ ] Không cho chart vượt grid nếu không hỗ trợ.
- [ ] Global filter phải map được vào dataset fields.

---

## 15. MVP implementation order

### Phase 1 — Foundation

- [ ] Setup FastAPI project.
- [ ] Setup PostgreSQL metadata DB.
- [ ] Setup auth/workspace cơ bản.
- [ ] CRUD data source.
- [ ] Test connection.
- [ ] Schema introspection.

### Phase 2 — Query & Dataset

- [ ] SQL editor API.
- [ ] Validate SQL.
- [ ] Preview SQL result.
- [ ] Save query.
- [ ] Create dataset from query.
- [ ] Infer columns schema.
- [ ] Dataset preview.

### Phase 3 — Chart Builder

- [ ] CRUD chart.
- [ ] Chart type selector.
- [ ] Field mapping UI.
- [ ] ECharts preview.
- [ ] Save chart config.

### Phase 4 — Dashboard Builder

- [ ] CRUD dashboard.
- [ ] Add chart to dashboard.
- [ ] Drag/drop/resize layout.
- [ ] Save layout.
- [ ] Dashboard viewer.
- [ ] Batch dashboard data API.

### Phase 5 — Production Hardening

- [ ] Redis cache.
- [ ] Async workers.
- [ ] RBAC.
- [ ] Versioning.
- [ ] Audit logs.
- [ ] Export.
- [ ] Public sharing.

---

## 16. Suggested backend Pydantic schemas

### 16.1. Chart encoding schema

```python
from pydantic import BaseModel
from typing import Any, Literal

class ChartFilter(BaseModel):
    field: str
    operator: Literal["=", "!=", ">", ">=", "<", "<=", "in", "between"]
    value: Any

class ChartEncodings(BaseModel):
    x: str | None = None
    y: str | None = None
    series: str | None = None
    color: str | None = None
    size: str | None = None
    filters: list[ChartFilter] = []
```

### 16.2. Dashboard layout schema

```python
from pydantic import BaseModel

class DashboardItemLayout(BaseModel):
    chart_id: str
    x: int
    y: int
    w: int
    h: int
    config: dict = {}

class DashboardUpdateRequest(BaseModel):
    name: str
    description: str | None = None
    items: list[DashboardItemLayout]
    global_filters: list[dict] = []
    theme_config: dict = {}
```

---

## 17. Suggested frontend types

```ts
export type DataType = 'string' | 'number' | 'date' | 'datetime' | 'boolean';
export type SemanticType = 'dimension' | 'measure' | 'time';
export type ChartType = 'bar' | 'line' | 'pie' | 'scatter' | 'table' | 'number';

export interface DatasetColumn {
  name: string;
  dataType: DataType;
  semanticType: SemanticType;
  displayName?: string;
  format?: string;
  isFilterable?: boolean;
  isGroupable?: boolean;
}

export interface ChartEncodings {
  x?: string;
  y?: string;
  series?: string;
  color?: string;
  size?: string;
  filters?: ChartFilter[];
}

export interface ChartConfig {
  id: string;
  name: string;
  datasetId: string;
  chartType: ChartType;
  encodings: ChartEncodings;
  echartsOption: Record<string, unknown>;
}

export interface DashboardItem {
  id: string;
  chartId: string;
  x: number;
  y: number;
  w: number;
  h: number;
  config?: Record<string, unknown>;
}
```

---

## 18. AI coding instructions

Khi AI coding agent triển khai, tuân thủ các rule sau:

1. Không hard-code chart data trong frontend.
2. Không connect database nguồn từ Next.js.
3. Tất cả query execution phải đi qua FastAPI.
4. Không lưu JavaScript function trong chart config.
5. ECharts option phải là JSON serializable.
6. Chart data phải được inject qua `dataset.source`.
7. Dashboard viewer nên dùng batch API để tránh N request cho N chart.
8. Query preview phải có limit và timeout.
9. Credential datasource phải được encrypt.
10. Viewer không được xem SQL nếu không có quyền.

---

## 19. Coding task prompts cho AI agent

### Prompt 1 — Backend models

```text
Implement SQLAlchemy models and Alembic migrations for:
- workspaces
- data_sources
- queries
- datasets
- charts
- dashboards
- dashboard_items
- dashboard_versions
- audit_logs

Use UUID primary keys, PostgreSQL JSONB fields, created_at and updated_at timestamps.
Do not implement business logic yet.
```

### Prompt 2 — Data source service

```text
Implement FastAPI CRUD endpoints for data sources.
Add test connection endpoint.
Encrypt datasource password before saving.
Never return encrypted_password in API responses.
Support PostgreSQL first.
```

### Prompt 3 — Query preview

```text
Implement query validation and preview API.
Only allow SELECT statements.
Block DDL and DML keywords.
Apply default LIMIT 1000 when missing.
Apply query timeout.
Return columns and rows.
Log execution in audit_logs.
```

### Prompt 4 — Dataset service

```text
Implement dataset creation from saved query.
When creating dataset, run a preview query and infer columns_schema.
Support preview dataset endpoint.
Support refresh_mode live and cache.
Use Redis for cache when refresh_mode is cache.
```

### Prompt 5 — Chart service

```text
Implement chart CRUD API.
Chart stores dataset_id, chart_type, encodings, echarts_option and transform_config.
Validate that encoding fields exist in dataset columns_schema.
Do not allow JavaScript functions in echarts_option.
```

### Prompt 6 — Dashboard service

```text
Implement dashboard CRUD API.
Dashboard contains dashboard_items with x, y, w, h layout.
Implement publish endpoint that creates dashboard_versions snapshot.
Implement GET /api/dashboards/{id}/data that returns data for all charts in batch.
Group charts by dataset_id to avoid duplicate query execution.
```

### Prompt 7 — Frontend chart renderer

```text
Create EChartRenderer React component for Next.js.
It receives chartConfig and rows.
Build final ECharts option by merging chartConfig.echartsOption with dataset.source.
Use encodings to set series.encode.
Ensure component is client-side only.
```

### Prompt 8 — Chart builder UI

```text
Build Chart Builder page.
Features:
- Select dataset
- Show dataset columns
- Select chart type
- Map x/y/series fields
- Preview with ECharts
- Edit chart name
- Save chart config
Use API client functions instead of hard-coded data.
```

### Prompt 9 — Dashboard builder UI

```text
Build Dashboard Builder page.
Features:
- Load dashboard
- Add existing chart
- Drag/drop/resize chart items
- Save layout
- Preview dashboard
- Publish dashboard
Use React Grid Layout or Gridstack.
```

---

## 20. Definition of Done

MVP được coi là hoàn thành khi:

- [ ] User tạo được data source PostgreSQL.
- [ ] User test connection thành công.
- [ ] User viết SELECT query và preview được dữ liệu.
- [ ] User lưu query.
- [ ] User tạo dataset từ query.
- [ ] User tạo chart từ dataset.
- [ ] User xem preview chart bằng ECharts.
- [ ] User tạo dashboard.
- [ ] User thêm chart vào dashboard.
- [ ] User kéo thả và resize chart.
- [ ] User lưu dashboard layout.
- [ ] User mở dashboard viewer và thấy dữ liệu thật.
- [ ] Backend có query timeout, limit và basic security guardrails.
- [ ] Chart config được lưu bằng JSON, không lưu JS code tùy ý.

---

## 21. Future features

Sau MVP có thể mở rộng:

- Query builder no-code.
- Dataset semantic layer.
- Dashboard global filters nâng cao.
- Drill-down chart.
- Cross-filter giữa các chart.
- Public embed dashboard.
- Export PDF.
- Email scheduled reports.
- Alert khi metric vượt ngưỡng.
- AI generate SQL từ natural language.
- AI suggest chart từ dataset.
- Row-level security theo user.
- Data lineage: datasource → query → dataset → chart → dashboard.

---

## 22. Lưu ý bảo mật quan trọng

1. Không bao giờ expose datasource password.
2. Không cho chạy SQL ngoài SELECT trong MVP.
3. Không dùng quyền database admin để query dữ liệu.
4. Không chạy query public dashboard bằng quyền unrestricted.
5. Không render arbitrary JS từ chart config.
6. Không cache dữ liệu nhạy cảm chung cho nhiều user khác quyền.
7. Luôn audit các hành động: create/update/delete/query execution/publish/share.

---

## 23. Tóm tắt kiến trúc chuẩn

```text
FastAPI
  = API chính, xử lý query, dataset, chart, dashboard, permission

Next.js
  = UI builder, viewer, editor, client-side ECharts rendering

PostgreSQL
  = metadata storage

Redis
  = query result cache, dashboard data cache, job state

Worker
  = long-running query, dataset refresh, export, scheduled report

ECharts
  = render chart từ JSON config + dataset.source
```

Nguyên tắc cuối cùng:

> Build dashboard builder như một BI mini-platform, không phải chỉ là màn hình vẽ chart. Nền tảng tốt nhất là tách rõ query, dataset, chart và dashboard ngay từ đầu.

