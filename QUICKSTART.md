"""
快速开始指南
"""
# AI Agent 接口测试框架 - 快速开始指南

## 1. 安装依赖

```bash
pip install -r requirements.txt
```

## 2. 启动服务

```bash
python main.py
```

服务将在 http://localhost:8000 启动

## 3. 访问文档

- API 文档: http://localhost:8000/docs
- ReDoc 文档: http://localhost:8000/redoc
- 框架首页: http://localhost:8000/

## 4. 基本使用

### 4.1 创建测试用例

```python
import requests

# 创建测试用例
test_case = {
    "name": "用户登录测试",
    "description": "测试用户登录接口",
    "method": "POST",
    "url": "https://api.example.com/login",
    "headers": {
        "Content-Type": "application/json"
    },
    "json_data": {
        "username": "testuser",
        "password": "testpass"
    },
    "assertions": [
        {"type": "status_code", "expected": 200},
        {"type": "response_time", "max_time": 1000},
        {"type": "json_path", "path": "$.success", "expected": True}
    ]
}

response = requests.post("http://localhost:8000/api/tests/", json=test_case)
test_id = response.json()["id"]
```

### 4.2 执行测试

```python
# 执行单个测试
result = requests.get(f"http://localhost:8000/api/tests/{test_id}/execute")

# 执行多个测试
execution = requests.post("http://localhost:8000/api/tests/execute", json=[test_id])
```

### 4.3 AI 生成测试用例

```python
# 使用 AI 生成测试用例
ai_request = {
    "description": "测试用户注册接口，验证用户名重复时的错误处理"
}

response = requests.post("http://localhost:8000/api/ai/generate-test", json=ai_request)
test_cases = response.json()["test_cases"]
```

### 4.4 生成测试报告

```python
# 生成测试报告
execution_id = execution.json()["id"]
report = requests.post(f"http://localhost:8000/api/reports/{execution_id}/generate")
```

## 5. 高级功能

### 5.1 数据驱动测试

1. 准备数据文件（Excel/JSON/CSV）
2. 上传数据文件
3. 创建测试用例时指定数据源
4. 使用变量语法 `${变量名}` 引用数据

### 5.2 批量测试

```python
# 获取所有测试用例
tests = requests.get("http://localhost:8000/api/tests/").json()

# 批量执行
test_ids = [test["id"] for test in tests]
execution = requests.post("http://localhost:8000/api/tests/execute", json=test_ids)
```

### 5.3 测试报告

- HTML 格式：美观的可视化报告
- JSON 格式：结构化数据，便于集成
- 支持下载和在线查看

## 6. 配置选项

### 6.1 环境变量

复制 `env.example` 为 `.env` 并修改配置：

```bash
cp env.example .env
```

### 6.2 OpenAI 配置（可选）

如需使用 AI 功能，请设置 OpenAI API Key：

```bash
export OPENAI_API_KEY=your_api_key_here
```

## 7. 示例代码

运行示例代码：

```bash
python examples/api_usage.py
```

## 8. 故障排除

### 8.1 常见问题

1. **服务启动失败**
   - 检查端口 8000 是否被占用
   - 确认 Python 版本 >= 3.8

2. **AI 功能不可用**
   - 检查是否安装了 openai 库
   - 确认 API Key 配置正确

3. **测试执行失败**
   - 检查网络连接
   - 确认目标 API 可访问

### 8.2 日志查看

服务日志会显示在控制台，生产环境建议配置日志文件。

## 9. 扩展开发

### 9.1 添加新的断言类型

在 `core/assertion.py` 中添加新的断言处理器。

### 9.2 添加新的数据源

在 `core/data_driver.py` 中添加新的数据加载器。

### 9.3 自定义报告模板

修改 `core/reporter.py` 中的 HTML 模板。

## 10. 最佳实践

1. **测试用例设计**
   - 使用描述性的测试名称
   - 包含正常和异常场景
   - 设置合理的超时时间

2. **断言策略**
   - 优先使用状态码断言
   - 添加响应时间断言
   - 使用 JSON 路径断言验证关键数据

3. **数据驱动**
   - 使用有意义的变量名
   - 准备充分的测试数据
   - 验证边界条件

4. **报告分析**
   - 定期查看测试报告
   - 关注失败和错误趋势
   - 优化慢速测试用例
