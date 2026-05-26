# Tài liệu yêu cầu chức năng: API Import trong Data Sources

## 1. Bối cảnh

Trong trang:

```txt
http://localhost:3000/data-sources
```

Cần bổ sung thêm một tab mới cho phép người dùng lấy dữ liệu từ API theo cách tương tự Postman ở mức cơ bản, preview dữ liệu API trả về, sau đó dùng Python để xử lý dữ liệu thành DataFrame và chuyển DataFrame đó thành table lưu trữ trong hệ thống.

Tên tab đề xuất:

```txt
API Import
```

hoặc:

```txt
API Connector
```

Mục tiêu là giúp user có thể tự lấy dữ liệu từ API bên ngoài, tự viết Python code để transform dữ liệu, rồi lưu kết quả thành bảng dữ liệu trong hệ thống.

---

## 2. Mục tiêu chính của chức năng

Chức năng mới cần hỗ trợ flow sau:

```txt
User cấu hình API request
→ Bấm Send Request
→ Hệ thống gọi API
→ Preview kết quả API trả về
→ User viết Python code xử lý response thành pandas DataFrame
→ Bấm Run Python
→ Preview DataFrame
→ Bấm Convert DF to Table
→ Mở popup cấu hình bảng lưu trữ
→ User tạo table trong hệ thống
```

Chức năng API request không cần đầy đủ như Postman, nhưng phải có các chức năng cơ bản giống Postman để user có thể gọi API thực tế.

---

## 3. Vị trí triển khai

Thêm một tab mới trong trang `/data-sources`.

Ví dụ giao diện tab:

```txt
[Existing Tab 1] [Existing Tab 2] [API Import]
```

Khi user chọn tab `API Import`, hiển thị giao diện API Import đầy đủ.

---

## 4. Tổng quan giao diện API Import

Tab `API Import` cần chia thành các khu vực chính:

```txt
1. API Request Builder
2. API Response Preview
3. Python Transform Code
4. DataFrame Preview
5. Convert DataFrame to Table Modal
```

Có thể bố trí theo layout dọc hoặc chia cột. Ví dụ:

```txt
--------------------------------------------------
API Request Builder
--------------------------------------------------
API Response Preview
--------------------------------------------------
Python Transform Code
--------------------------------------------------
DataFrame Preview
--------------------------------------------------
```

Nếu muốn giống Postman hơn, có thể bố trí như sau:

```txt
--------------------------------------------------
Method | URL input                         | Send
--------------------------------------------------
Tabs: Params | Headers | Body
--------------------------------------------------
Response Preview
--------------------------------------------------
Python Transform + DataFrame Preview
--------------------------------------------------
```

---

# 5. API Request Builder

## 5.1 Mục tiêu

Khu vực này cần hoạt động giống Postman ở mức cơ bản. User có thể cấu hình request API, bao gồm method, URL, query params, headers và body.

Không cần implement toàn bộ tính năng nâng cao của Postman như collection, environment, auth helper, pre-request script, test script, cookie manager, history phức tạp. Tuy nhiên các chức năng cơ bản phải đủ để gọi được API thực tế.

---

## 5.2 Method Selector

Cần có dropdown chọn HTTP method.

Danh sách method bắt buộc:

```txt
GET
POST
PUT
PATCH
DELETE
```

Default:

```txt
GET
```

Khi đổi method, UI Body nên phản ứng phù hợp:

- `GET`, `DELETE`: vẫn có thể cho phép body nhưng nên mặc định ẩn hoặc cảnh báo nhẹ.
- `POST`, `PUT`, `PATCH`: hiển thị rõ phần Body.

---

## 5.3 URL Input

Cần có input nhập URL API.

Ví dụ:

```txt
https://api.example.com/users
```

Validation:

- URL không được rỗng.
- URL phải là URL hợp lệ.
- Nên hỗ trợ cả query string trực tiếp trong URL, ví dụ:

```txt
https://api.example.com/users?page=1&limit=100
```

Nếu user vừa nhập query string trong URL vừa nhập Query Params ở tab Params, hệ thống cần merge params hợp lý.

---

## 5.4 Send Request Button

Có button:

```txt
Send Request
```

Yêu cầu:

- Disable nếu URL rỗng hoặc không hợp lệ.
- Khi bấm, hiển thị loading.
- Sau khi API trả về, hiển thị response ở khu vực preview.
- Nếu API lỗi, hiển thị lỗi rõ ràng.

Ví dụ trạng thái loading:

```txt
Sending request...
```

Ví dụ lỗi:

```txt
Request failed: 401 Unauthorized
```

---

# 6. Postman-like Request Tabs

Để giống Postman ở mức cơ bản, trong API Request Builder cần có các tab cấu hình request.

Các tab bắt buộc:

```txt
Params
Headers
Body
```

Có thể bổ sung tab `Auth` nếu codebase hỗ trợ nhanh, nhưng không bắt buộc ở phase đầu.

---

## 6.1 Params Tab

Tab `Params` dùng để nhập Query Parameters.

UI dạng key-value table:

```txt
Enabled | Key       | Value
[x]     | page      | 1
[x]     | limit     | 100
```

Chức năng cần có:

- Add param.
- Remove param.
- Enable/disable từng param.
- Không gửi param bị disable.
- Bỏ qua row không có key.

Button:

```txt
+ Add Param
```

Khi gửi request, query params được append vào URL.

Ví dụ:

```txt
URL: https://api.example.com/users
Params:
page = 1
limit = 100

Final URL:
https://api.example.com/users?page=1&limit=100
```

---

## 6.2 Headers Tab

Tab `Headers` dùng để nhập HTTP headers.

UI dạng key-value table:

```txt
Enabled | Key             | Value
[x]     | Authorization   | Bearer token_here
[x]     | Content-Type    | application/json
```

Chức năng cần có:

- Add header.
- Remove header.
- Enable/disable từng header.
- Không gửi header bị disable.
- Bỏ qua row không có key.

Button:

```txt
+ Add Header
```

Lưu ý bảo mật:

- Không log giá trị `Authorization`.
- Không hiển thị token trong error log.
- Nếu có request history sau này thì không lưu token plaintext.

---

## 6.3 Body Tab

Tab `Body` dùng để nhập request body.

Ở phase đầu, chỉ cần hỗ trợ JSON body.

UI đề xuất:

```txt
Body type: JSON

{
  "name": "John",
  "email": "john@example.com"
}
```

Yêu cầu:

- Dùng textarea hoặc JSON/code editor.
- Validate JSON trước khi gửi request.
- Nếu JSON không hợp lệ, báo lỗi trước khi gửi.
- Với method `POST`, `PUT`, `PATCH`, body được gửi theo JSON.

Nếu user chọn method `GET`, có thể vẫn hiển thị Body tab nhưng nên có note:

```txt
GET requests usually do not use a request body.
```

---

## 6.4 Optional Auth Tab

Không bắt buộc trong phase đầu. Nếu muốn làm giống Postman hơn, có thể thêm tab `Auth` đơn giản.

Auth types đề xuất:

```txt
No Auth
Bearer Token
Basic Auth
API Key
```

Tuy nhiên nếu thêm Auth tab thì cần map về headers/query params:

- Bearer Token → `Authorization: Bearer <token>`
- Basic Auth → `Authorization: Basic <base64>`
- API Key → có thể chọn gửi qua header hoặc query param

Nếu chưa cần, có thể để user tự nhập trong Headers.

---

# 7. API Response Preview

## 7.1 Mục tiêu

Sau khi user bấm `Send Request`, hệ thống cần hiển thị response trả về từ API giống Postman ở mức cơ bản.

Cần hiển thị:

```txt
Status
Duration
Size
Response body
Response headers
```

Ví dụ:

```txt
Status: 200 OK
Time: 532ms
Size: 24KB
```

---

## 7.2 Response Preview Tabs

Response Preview nên có các tab:

```txt
Body
Headers
Raw
```

Nếu response là JSON, trong tab Body hiển thị JSON đã format đẹp.

Ví dụ:

```json
{
  "data": [
    {
      "id": 1,
      "name": "Alice"
    }
  ]
}
```

Nếu response là text, hiển thị raw text.

Nếu response không parse được JSON, vẫn lưu `response_text` để Python có thể xử lý.

---

## 7.3 Response Data Available for Python

Sau khi API trả về, cần lưu response thành các biến nội bộ:

```ts
responseJson
responseText
responseHeaders
responseStatus
```

Các biến này sẽ được truyền sang Python Transform Code.

Trong Python, user cần truy cập được tối thiểu:

```python
response_json
response_text
```

Nếu có thể, thêm:

```python
response_headers
response_status
```

---

## 7.4 Error Handling

Cần xử lý các lỗi sau:

- URL invalid.
- Network error.
- Timeout.
- API trả về HTTP status lỗi như 400, 401, 403, 404, 500.
- Response quá lớn.
- JSON parse error.

Lưu ý:

HTTP status 400/500 vẫn có thể có response body. Vì vậy hệ thống vẫn nên preview body trả về thay vì chỉ báo lỗi chung chung.

Ví dụ:

```txt
Status: 401 Unauthorized
```

Body:

```json
{
  "error": "Invalid API token"
}
```

---

# 8. Python Transform Code

## 8.1 Mục tiêu

Sau khi API trả về dữ liệu, user cần có một khu vực để tự viết Python code xử lý response thành pandas DataFrame.

Khu vực này không cần tự động generate logic phức tạp. User sẽ tự code.

Hệ thống chỉ cần:

- Cung cấp biến input từ API response.
- Cho user viết Python code.
- Chạy code.
- Lấy biến output tên `df`.
- Kiểm tra `df` là pandas DataFrame.
- Preview DataFrame.

---

## 8.2 Python Code Editor

Thêm khu vực:

```txt
Python Transform Code
```

Dùng code editor nếu project đã có:

- Monaco Editor
- CodeMirror
- Ace Editor

Nếu chưa có, dùng textarea trước cũng được.

Default Python code:

```python
import pandas as pd

# Available variables:
# response_json: parsed JSON response from API
# response_text: raw text response from API
# response_headers: response headers from API
# response_status: HTTP status code

# Example 1: API returns a list of objects
df = pd.DataFrame(response_json)

# Example 2: API returns an object with nested data
# df = pd.DataFrame(response_json["data"])

# The final result must be assigned to variable: df
```

---

## 8.3 Run Python Button

Có button:

```txt
Run Python
```

Yêu cầu:

- Disable nếu chưa có API response.
- Khi chạy hiển thị loading.
- Nếu code chạy thành công và có biến `df`, hiển thị DataFrame Preview.
- Nếu code lỗi, hiển thị error.

Ví dụ lỗi:

```txt
Python error: KeyError: 'data'
```

Ví dụ nếu không có biến `df`:

```txt
Python code must assign the final DataFrame to variable `df`.
```

Ví dụ nếu `df` không phải DataFrame:

```txt
Variable `df` must be a pandas DataFrame.
```

---

# 9. Python Execution Architecture

Cần inspect codebase để chọn cách chạy Python phù hợp.

Có 2 hướng triển khai chính.

---

## 9.1 Option A: Backend Python Execution

Nếu hệ thống có backend hoặc có thể chạy Python process, tạo endpoint:

```txt
POST /api/data-sources/api-import/run-python
```

Payload:

```json
{
  "responseJson": {},
  "responseText": "",
  "responseHeaders": {},
  "responseStatus": 200,
  "pythonCode": "import pandas as pd\ndf = pd.DataFrame(response_json)"
}
```

Response success:

```json
{
  "columns": ["id", "name", "email"],
  "rows": [
    {
      "id": 1,
      "name": "Alice",
      "email": "alice@example.com"
    }
  ],
  "rowCount": 1,
  "dtypes": {
    "id": "integer",
    "name": "string",
    "email": "string"
  }
}
```

Response error:

```json
{
  "error": "NameError: name 'x' is not defined"
}
```

### Security requirement

Vì đây là user-generated Python code, bắt buộc phải có sandbox hoặc môi trường hạn chế.

Không cho phép Python code:

- Truy cập filesystem.
- Gọi network.
- Gọi shell command.
- Đọc environment variables.
- Chạy vô hạn không timeout.

Cần có:

- Execution timeout.
- Memory limit.
- Row limit.
- Output size limit.

---

## 9.2 Option B: Browser-side Python bằng Pyodide

Nếu project frontend-only hoặc chưa có backend Python, có thể dùng Pyodide.

Cài đặt:

```bash
npm install pyodide
```

Luồng xử lý:

```txt
Load Pyodide ở client
→ Inject response_json / response_text vào Python globals
→ User chạy Python code
→ Lấy biến df
→ Convert df.to_json(orient="records")
→ Render DataFrame preview
```

Pseudo flow:

```ts
const pyodide = await loadPyodide();
await pyodide.loadPackage("pandas");

pyodide.globals.set("response_json", responseJson);
pyodide.globals.set("response_text", responseText);
pyodide.globals.set("response_headers", responseHeaders);
pyodide.globals.set("response_status", responseStatus);

await pyodide.runPythonAsync(userPythonCode);

const recordsJson = pyodide.runPython(`
df.to_json(orient="records")
`);
```

Lưu ý:

- Pyodide load lần đầu có thể chậm, cần loading state.
- Cần bắt lỗi Python.
- Cần kiểm tra biến `df` tồn tại.
- Cần kiểm tra `df` là pandas DataFrame.

---

# 10. DataFrame Preview

## 10.1 Mục tiêu

Sau khi Python chạy thành công, hiển thị preview DataFrame để user kiểm tra trước khi lưu thành table.

Khu vực này hiển thị:

```txt
DataFrame Preview
Rows: xxx
Columns: xxx
```

Hiển thị bảng preview khoảng 50 dòng đầu tiên.

Nếu dữ liệu nhiều:

```txt
Showing first 50 rows
```

---

## 10.2 DataFrame Table Preview

Table preview cần hỗ trợ:

- Header là tên cột DataFrame.
- Row là dữ liệu DataFrame.
- Horizontal scroll nếu nhiều cột.
- Empty state nếu chưa có DataFrame.

Empty state:

```txt
Run Python code to transform API response into a DataFrame.
```

---

## 10.3 Convert DF to Table Button

Có button:

```txt
Convert DF to Table
```

Yêu cầu:

- Chỉ enable khi đã có DataFrame hợp lệ.
- Khi bấm, mở popup cấu hình table lưu trữ.

---

# 11. Convert DataFrame to Table Modal

## 11.1 Mục tiêu

Popup này cho phép user cấu hình cách lưu DataFrame thành table trong hệ thống.

Popup title:

```txt
Create Table from DataFrame
```

---

## 11.2 Field: Table Name

Input bắt buộc.

Ví dụ:

```txt
api_users
```

Validation:

- Không rỗng.
- Không chứa ký tự đặc biệt nguy hiểm.
- Không bắt đầu bằng số nếu database không hỗ trợ.
- Nên normalize về snake_case nếu hệ thống đang dùng convention này.
- Không trùng tên table nếu hệ thống không hỗ trợ overwrite.

---

## 11.3 Field: Description

Textarea optional.

Default gợi ý:

```txt
Imported from API endpoint: https://api.example.com/users
```

---

## 11.4 Field: Storage Destination

Nếu hệ thống có workspace/database/schema/project thì cho user chọn.

Ví dụ:

```txt
Workspace
Database
Schema
Project
```

Nếu hệ thống chỉ có một nơi lưu table, có thể bỏ qua field này.

---

## 11.5 Column Mapping

Hiển thị danh sách column từ DataFrame.

Ví dụ:

```txt
Include | Source Column | Target Column | Type     | Nullable
[x]     | id            | id            | integer  | false
[x]     | name          | name          | string   | true
[x]     | email         | email         | string   | true
```

User cần có thể:

- Include/exclude từng column.
- Đổi tên column khi lưu.
- Chỉnh type nếu cần.
- Chỉnh nullable nếu hệ thống hỗ trợ.

Type đề xuất:

```txt
string
integer
float
boolean
datetime
json
```

Hệ thống nên tự suggest type dựa trên dtype của DataFrame.

---

## 11.6 Create Table Button

Có button:

```txt
Create Table
```

Yêu cầu:

- Disable nếu config invalid.
- Khi bấm, hiển thị loading.
- Nếu thành công, hiển thị success message.
- Nếu có route table detail, cho phép user mở table vừa tạo.

Success message:

```txt
Table created successfully.
```

Error message ví dụ:

```txt
Table name already exists.
```

---

# 12. API Endpoints đề xuất

Tùy codebase hiện tại có backend hay không, có thể tạo hoặc tái sử dụng các endpoint sau.

---

## 12.1 Call External API Endpoint

Endpoint:

```txt
POST /api/data-sources/api-import/request
```

Payload:

```json
{
  "method": "GET",
  "url": "https://api.example.com/users",
  "headers": {
    "Authorization": "Bearer xxx"
  },
  "queryParams": {
    "page": "1",
    "limit": "100"
  },
  "body": null
}
```

Response:

```json
{
  "status": 200,
  "statusText": "OK",
  "headers": {},
  "data": {},
  "rawText": "",
  "durationMs": 532,
  "sizeBytes": 24000
}
```

Yêu cầu:

- Có timeout.
- Có giới hạn response size.
- Có xử lý JSON/text.
- Không log sensitive headers.

---

## 12.2 Run Python Endpoint

Endpoint:

```txt
POST /api/data-sources/api-import/run-python
```

Payload:

```json
{
  "responseJson": {},
  "responseText": "",
  "responseHeaders": {},
  "responseStatus": 200,
  "pythonCode": "import pandas as pd\ndf = pd.DataFrame(response_json)"
}
```

Response success:

```json
{
  "columns": [],
  "rows": [],
  "rowCount": 0,
  "dtypes": {}
}
```

Response error:

```json
{
  "error": "Python runtime error message"
}
```

---

## 12.3 Create Table Endpoint

Endpoint:

```txt
POST /api/data-sources/api-import/create-table
```

Payload:

```json
{
  "tableName": "api_users",
  "description": "Imported from API",
  "columns": [
    {
      "sourceName": "id",
      "targetName": "id",
      "type": "integer",
      "nullable": false,
      "include": true
    }
  ],
  "rows": [
    {
      "id": 1,
      "name": "Alice"
    }
  ]
}
```

Response:

```json
{
  "success": true,
  "tableId": "xxx",
  "tableName": "api_users"
}
```

---

# 13. State Management đề xuất

Trong component API Import, cần quản lý các state chính:

```ts
type HttpMethod = "GET" | "POST" | "PUT" | "PATCH" | "DELETE";

type KeyValuePair = {
  key: string;
  value: string;
  enabled: boolean;
};

type ApiRequestConfig = {
  method: HttpMethod;
  url: string;
  headers: KeyValuePair[];
  queryParams: KeyValuePair[];
  body: string;
};

type ApiResponsePreview = {
  status: number;
  statusText: string;
  headers: Record<string, string>;
  data: unknown;
  rawText: string;
  durationMs: number;
  sizeBytes: number;
};

type DataFramePreviewResult = {
  columns: string[];
  rows: Record<string, unknown>[];
  rowCount: number;
  dtypes?: Record<string, string>;
};

type TableColumnConfig = {
  sourceName: string;
  targetName: string;
  type: "string" | "integer" | "float" | "boolean" | "datetime" | "json";
  nullable: boolean;
  include: boolean;
};

type CreateTableConfig = {
  tableName: string;
  description?: string;
  columns: TableColumnConfig[];
};
```

Các state cần có:

```ts
method
url
headers
queryParams
body

apiResponse
apiResponseError
isSendingRequest

pythonCode
pythonRunResult
pythonRunError
isRunningPython

dataFrameColumns
dataFrameRows
dataFrameDtypes

isCreateTableModalOpen
tableConfig
isCreatingTable
createTableError
```

---

# 14. Validation Requirements

## 14.1 API Request Validation

Cần validate:

- URL không rỗng.
- URL hợp lệ.
- Method hợp lệ.
- Header row có key nếu value được nhập.
- Query param row có key nếu value được nhập.
- Body JSON hợp lệ nếu method có body.

---

## 14.2 Python Validation

Cần validate:

- Python code không rỗng.
- Đã có API response trước khi chạy Python.
- Sau khi chạy phải có biến `df`.
- `df` phải là pandas DataFrame.
- DataFrame phải convert được sang JSON records.

---

## 14.3 Create Table Validation

Cần validate:

- Table name không rỗng.
- Table name hợp lệ.
- Không trùng table name nếu hệ thống yêu cầu unique.
- Ít nhất một column được include.
- Target column names không được trùng nhau.
- Column type hợp lệ.
- Rows không rỗng, trừ khi hệ thống cho phép tạo empty table.

---

# 15. Security Requirements

Chức năng này có rủi ro bảo mật vì user có thể nhập API token và Python code.

Yêu cầu bắt buộc:

- Không log `Authorization` header.
- Không log API keys.
- Không lưu token plaintext nếu chưa có secret manager.
- Không expose token ra client log hoặc server log.
- API request cần timeout.
- API response cần size limit.
- Python execution cần sandbox.
- Python execution cần timeout.
- Python execution cần memory/output limit.
- Không cho Python code truy cập filesystem, network, shell command, environment variables nếu chưa có sandbox an toàn.

Cần hiển thị warning nhỏ:

```txt
Only use API credentials that you are authorized to access. Sensitive credentials are not stored by default.
```

---

# 16. UX Requirements

Giao diện cần có các trạng thái rõ ràng.

## 16.1 Empty States

Response empty state:

```txt
Send an API request to preview the response here.
```

Python empty state:

```txt
Run Python code to transform API response into a DataFrame.
```

DataFrame empty state:

```txt
No DataFrame preview yet.
```

---

## 16.2 Loading States

Khi gửi API:

```txt
Sending request...
```

Khi chạy Python:

```txt
Running Python...
```

Khi tạo table:

```txt
Creating table...
```

---

## 16.3 Button Disable Rules

```txt
Send Request disabled nếu URL invalid
Run Python disabled nếu chưa có API response
Convert DF to Table disabled nếu chưa có DataFrame hợp lệ
Create Table disabled nếu table config invalid
```

---

# 17. Suggested Component Structure

Tùy codebase hiện tại, nhưng có thể tách component như sau:

```txt
DataSourcesPage
  Tabs
    ExistingTabs
    ApiImportTab
```

Components đề xuất:

```txt
ApiImportTab
ApiRequestBuilder
RequestParamsEditor
RequestHeadersEditor
RequestBodyEditor
KeyValueEditor
ApiResponsePreview
PythonTransformEditor
DataFramePreview
CreateTableFromDataFrameModal
```

Nếu codebase đang dùng shadcn/ui, Material UI, Ant Design hoặc component library riêng, hãy dùng theo convention hiện tại. Không tự tạo design system mới nếu project đã có sẵn.

---

# 18. Acceptance Criteria

Chức năng được xem là hoàn thành khi đạt các tiêu chí sau:

- Trang `/data-sources` có thêm tab mới `API Import` hoặc `API Connector`.
- User có thể chọn HTTP method.
- User có thể nhập URL.
- User có thể thêm/sửa/xóa/enable/disable Query Params.
- User có thể thêm/sửa/xóa/enable/disable Headers.
- User có thể nhập JSON Body cho POST/PUT/PATCH.
- User bấm `Send Request` và gọi được API thật.
- Response preview hiển thị status, time, size.
- Response preview có tab Body, Headers, Raw.
- JSON response được format đẹp.
- Text response vẫn preview được.
- HTTP error vẫn hiển thị response body nếu có.
- Có khu vực Python Transform Code.
- Python code nhận được biến `response_json` và `response_text`.
- User chạy Python và tạo được biến `df`.
- Hệ thống validate `df` là pandas DataFrame.
- Preview được DataFrame dạng table.
- Có button `Convert DF to Table`.
- Bấm button mở modal cấu hình table.
- Modal cho nhập table name, description và mapping columns.
- User có thể create table từ DataFrame.
- Có loading, empty state, error state đầy đủ.
- Không làm hỏng các tab/chức năng hiện có trong `/data-sources`.

---

# 19. Out of Scope cho phase đầu

Không cần làm trong phase đầu:

- Postman collection.
- Request history nâng cao.
- Environment variables.
- Pre-request script.
- Test script.
- Cookie manager.
- OAuth flow phức tạp.
- Auto pagination.
- Scheduled sync.
- Webhook.
- Save connector để chạy lại định kỳ.
- Data lineage.
- Table versioning.

Tuy nhiên code nên viết đủ sạch để có thể mở rộng các chức năng này trong tương lai.

---

# 20. Hướng dẫn cho AI Vibe Coding

Khi triển khai, AI cần thực hiện theo thứ tự sau:

1. Inspect codebase để tìm page `/data-sources`.
2. Xác định tab hiện tại được implement ở đâu.
3. Thêm tab mới `API Import` theo style hiện có.
4. Tạo UI API Request Builder giống Postman cơ bản.
5. Implement gọi API với method, URL, params, headers, body.
6. Implement response preview.
7. Thêm Python Transform Code editor.
8. Chọn cách chạy Python phù hợp: backend Python hoặc Pyodide.
9. Validate output bắt buộc là pandas DataFrame tên `df`.
10. Render DataFrame preview.
11. Thêm button `Convert DF to Table`.
12. Thêm modal cấu hình table.
13. Kết nối với service/API tạo table hiện có trong hệ thống.
14. Bổ sung validation, loading, error, toast.
15. Test lại toàn bộ flow từ API đến table.

---

# 21. Prompt ngắn để đưa cho AI coding agent

```txt
Hãy inspect codebase hiện tại và triển khai thêm một tab mới trong trang /data-sources tên là API Import.

Tab này phải hoạt động như Postman ở mức cơ bản: user chọn HTTP method, nhập URL, cấu hình Query Params, Headers, JSON Body, bấm Send Request để gọi API thật, và preview response gồm status, duration, size, body, headers, raw response.

Sau khi có API response, thêm khu vực Python Transform Code để user tự viết Python xử lý response thành pandas DataFrame. Python runtime cần cung cấp sẵn các biến response_json, response_text, response_headers, response_status. Kết quả cuối cùng bắt buộc phải gán vào biến df. Nếu không có df hoặc df không phải pandas DataFrame thì báo lỗi.

Sau khi chạy Python thành công, preview DataFrame dạng table, hiển thị row count, column count và 50 dòng đầu tiên. Thêm button Convert DF to Table. Khi bấm, mở modal Create Table from DataFrame để user nhập table name, description, chọn destination nếu hệ thống có, và cấu hình column mapping gồm include, source column, target column, type, nullable.

Sau khi user bấm Create Table, lưu DataFrame thành table trong hệ thống bằng service/API hiện có. Nếu chưa có endpoint phù hợp, tạo endpoint cần thiết theo convention codebase.

Yêu cầu có loading state, empty state, error state, validation đầy đủ. Không làm hỏng các tab hiện có trong /data-sources. Follow style/component library hiện tại của project. Không cần implement đầy đủ Postman nâng cao như collection, environment, OAuth, history, pre-request script, test script hay scheduled sync trong phase đầu.
```

