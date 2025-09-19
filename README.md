# AI Agent 接口测试框架

一个基于 AI Agent 的智能接口测试框架，支持自然语言生成测试用例、数据驱动测试和自动化测试报告生成。

## 功能特性

- 🚀 **智能测试生成**：通过自然语言描述自动生成测试用例
- 📊 **数据驱动测试**：支持 Excel、JSON、CSV 数据源
- 🔍 **全面断言支持**：响应状态码、内容、时间等多维度验证
- 📈 **详细测试报告**：HTML 和 JSON 格式的测试报告
- 🤖 **AI Agent 服务**：RESTful API 接口，支持 AI 调用
- ⚡ **高性能**：基于 FastAPI 和异步处理

## 快速开始

### 安装依赖
```bash
pip install -r requirements.txt
```

### 启动 Agent 服务
```bash
python main.py
```

### 使用示例

#### 1. 通过 API 创建测试用例
```python
import requests

# 创建测试用例
response = requests.post("http://localhost:8000/api/tests", json={
    "name": "用户登录测试",
    "description": "测试用户登录接口",
    "method": "POST",
    "url": "https://api.example.com/login",
    "headers": {"Content-Type": "application/json"},
    "data": {"username": "test", "password": "123456"},
    "assertions": [
        {"type": "status_code", "expected": 200},
        {"type": "response_time", "max_time": 1000},
        {"type": "json_path", "path": "$.success", "expected": True}
    ]
})
```

#### 2. 通过自然语言生成测试
```python
# 使用 AI 生成测试用例
response = requests.post("http://localhost:8000/api/ai/generate-test", json={
    "description": "测试用户注册接口，验证用户名重复时的错误处理"
})
```

#### 3. 执行测试并生成报告
```python
# 执行测试
response = requests.post("http://localhost:8000/api/tests/execute", json={
    "test_ids": [1, 2, 3]
})

# 获取测试报告
response = requests.get("http://localhost:8000/api/reports/latest")
```

## 项目结构

```
aiAgent/
├── main.py                 # FastAPI 应用入口
├── core/                   # 核心框架代码
│   ├── __init__.py
│   ├── test_engine.py      # 测试执行引擎
│   ├── assertion.py        # 断言处理
│   ├── data_driver.py      # 数据驱动
│   └── reporter.py         # 报告生成
├── models/                 # 数据模型
│   ├── __init__.py
│   ├── test_case.py        # 测试用例模型
│   └── report.py           # 报告模型
├── api/                    # API 路由
│   ├── __init__.py
│   ├── test_routes.py      # 测试相关路由
│   ├── ai_routes.py        # AI 相关路由
│   └── report_routes.py    # 报告相关路由
├── services/               # 业务服务
│   ├── __init__.py
│   ├── ai_service.py       # AI 服务
│   └── test_service.py     # 测试服务
├── utils/                  # 工具函数
│   ├── __init__.py
│   ├── http_client.py      # HTTP 客户端
│   └── file_handler.py     # 文件处理
├── tests/                  # 测试用例
│   ├── __init__.py
│   └── test_examples/      # 示例测试
├── reports/                # 测试报告输出目录
└── data/                   # 测试数据
    ├── excel/
    ├── json/
    └── csv/
```

## API 文档

启动服务后访问 `http://localhost:8000/docs` 查看完整的 API 文档。

## 许可证

MIT License
