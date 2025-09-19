"""
数据模型定义
"""
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class HttpMethod(str, Enum):
    """HTTP 方法枚举"""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"


class AssertionType(str, Enum):
    """断言类型枚举"""
    STATUS_CODE = "status_code"
    RESPONSE_TIME = "response_time"
    JSON_PATH = "json_path"
    CONTAINS = "contains"
    EQUALS = "equals"
    REGEX = "regex"
    HEADER = "header"


class TestStatus(str, Enum):
    """测试状态枚举"""
    PASSED = "passed"
    FAILED = "failed"
    ERROR = "error"
    SKIPPED = "skipped"


class DataSourceType(str, Enum):
    """数据源类型枚举"""
    EXCEL = "excel"
    JSON = "json"
    CSV = "csv"
    DATABASE = "database"


class Assertion(BaseModel):
    """断言模型"""
    type: AssertionType
    expected: Any
    actual: Optional[Any] = None
    passed: Optional[bool] = None
    message: Optional[str] = None
    path: Optional[str] = None  # 用于 JSON_PATH 断言
    max_time: Optional[float] = None  # 用于响应时间断言


class TestCase(BaseModel):
    """测试用例模型"""
    id: Optional[int] = None
    name: str
    description: Optional[str] = None
    method: HttpMethod
    url: str
    headers: Optional[Dict[str, str]] = None
    params: Optional[Dict[str, Any]] = None
    data: Optional[Dict[str, Any]] = None
    json_data: Optional[Dict[str, Any]] = None
    assertions: List[Assertion] = Field(default_factory=list)
    data_source: Optional[str] = None
    timeout: Optional[float] = 30.0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class TestResult(BaseModel):
    """测试结果模型"""
    test_id: int
    test_name: str
    status: TestStatus
    response_time: float
    status_code: Optional[int] = None
    response_body: Optional[str] = None
    response_headers: Optional[Dict[str, str]] = None
    assertions: List[Assertion] = Field(default_factory=list)
    error_message: Optional[str] = None
    executed_at: datetime


class TestExecution(BaseModel):
    """测试执行模型"""
    id: Optional[int] = None
    test_ids: List[int]
    status: str = "pending"
    results: List[TestResult] = Field(default_factory=list)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    total_tests: int = 0
    passed_tests: int = 0
    failed_tests: int = 0
    error_tests: int = 0


class TestReport(BaseModel):
    """测试报告模型"""
    id: Optional[int] = None
    execution_id: int
    title: str
    summary: Dict[str, Any]
    results: List[TestResult]
    generated_at: datetime
    report_path: Optional[str] = None


class AITestGenerationRequest(BaseModel):
    """AI 测试生成请求模型"""
    description: str
    api_spec: Optional[Dict[str, Any]] = None
    examples: Optional[List[Dict[str, Any]]] = None
    constraints: Optional[List[str]] = None


class AITestGenerationResponse(BaseModel):
    """AI 测试生成响应模型"""
    test_cases: List[TestCase]
    suggestions: List[str]
    confidence: float


class DataFile(BaseModel):
    """数据文件模型"""
    id: Optional[int] = None
    filename: str
    file_type: DataSourceType
    file_path: str
    columns: Optional[List[str]] = None
    row_count: Optional[int] = None
    uploaded_at: Optional[datetime] = None
