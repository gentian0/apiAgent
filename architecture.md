"""
AI Agent 接口测试框架 - 架构设计文档

## 整体架构

1. **Agent 服务层** (FastAPI)
   - 接收 AI 调用指令
   - 提供 RESTful API 接口
   - 处理自然语言请求

2. **核心测试引擎**
   - HTTP 请求处理
   - 断言验证
   - 数据驱动测试
   - 测试执行管理

3. **AI 集成层**
   - 自然语言处理
   - 测试用例生成
   - 智能断言建议

4. **报告生成层**
   - HTML 报告
   - JSON 数据导出
   - 测试结果分析

## Agent 接口规范

### 1. 测试用例管理
- POST /api/tests - 创建测试用例
- GET /api/tests - 获取测试用例列表
- GET /api/tests/{id} - 获取单个测试用例
- PUT /api/tests/{id} - 更新测试用例
- DELETE /api/tests/{id} - 删除测试用例

### 2. AI 智能功能
- POST /api/ai/generate-test - 通过自然语言生成测试用例
- POST /api/ai/analyze-response - 分析响应并建议断言
- POST /api/ai/optimize-test - 优化测试用例

### 3. 测试执行
- POST /api/tests/execute - 执行测试用例
- GET /api/tests/{id}/execute - 执行单个测试用例
- POST /api/tests/batch-execute - 批量执行测试

### 4. 报告管理
- GET /api/reports - 获取报告列表
- GET /api/reports/{id} - 获取单个报告
- GET /api/reports/latest - 获取最新报告
- POST /api/reports/generate - 生成报告

### 5. 数据驱动
- POST /api/data/upload - 上传测试数据文件
- GET /api/data/files - 获取数据文件列表
- POST /api/tests/{id}/bind-data - 绑定测试数据

## 数据模型设计

### 测试用例模型
```python
class TestCase:
    id: int
    name: str
    description: str
    method: str  # GET, POST, PUT, DELETE
    url: str
    headers: Dict[str, str]
    params: Dict[str, Any]
    data: Dict[str, Any]
    assertions: List[Assertion]
    data_source: Optional[str]
    created_at: datetime
    updated_at: datetime
```

### 断言模型
```python
class Assertion:
    type: str  # status_code, response_time, json_path, contains, equals
    expected: Any
    actual: Any
    passed: bool
    message: str
```

### 测试结果模型
```python
class TestResult:
    test_id: int
    status: str  # passed, failed, error
    response_time: float
    status_code: int
    response_body: str
    assertions: List[Assertion]
    error_message: Optional[str]
    executed_at: datetime
```

## AI 调用场景

1. **自然语言生成测试用例**
   - 输入：接口描述（如"测试用户登录接口"）
   - 输出：完整的测试用例配置

2. **智能断言建议**
   - 输入：API 响应示例
   - 输出：推荐的断言规则

3. **测试用例优化**
   - 输入：现有测试用例
   - 输出：优化建议和改进方案

4. **异常场景生成**
   - 输入：正常测试用例
   - 输出：边界条件和异常场景测试
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum

class HttpMethod(str, Enum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"

class AssertionType(str, Enum):
    STATUS_CODE = "status_code"
    RESPONSE_TIME = "response_time"
    JSON_PATH = "json_path"
    CONTAINS = "contains"
    EQUALS = "equals"
    REGEX = "regex"
    HEADER = "header"

class TestStatus(str, Enum):
    PASSED = "passed"
    FAILED = "failed"
    ERROR = "error"
    SKIPPED = "skipped"

class DataSourceType(str, Enum):
    EXCEL = "excel"
    JSON = "json"
    CSV = "csv"
    DATABASE = "database"
