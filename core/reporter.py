"""
测试报告生成模块
"""
import json
from typing import Dict, Any, List
from datetime import datetime
from pathlib import Path
from jinja2 import Template
from models.test_case import TestExecution, TestReport, TestResult


class ReportGenerator:
    """测试报告生成器"""
    
    def __init__(self, reports_dir: str = "reports"):
        self.reports_dir = Path(reports_dir)
        self.reports_dir.mkdir(exist_ok=True)
    
    def generate_html_report(self, execution: TestExecution, title: str = "接口测试报告") -> TestReport:
        """生成 HTML 测试报告"""
        report_id = int(datetime.now().timestamp())
        
        # 准备报告数据
        summary = self._generate_summary(execution)
        report_data = {
            "title": title,
            "summary": summary,
            "execution": execution,
            "generated_at": datetime.now(),
            "report_id": report_id
        }
        
        # 生成 HTML 内容
        html_content = self._render_html_template(report_data)
        
        # 保存报告文件
        report_filename = f"test_report_{report_id}.html"
        report_path = self.reports_dir / report_filename
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        # 创建报告对象
        report = TestReport(
            id=report_id,
            execution_id=execution.id or 0,
            title=title,
            summary=summary,
            results=execution.results,
            generated_at=datetime.now(),
            report_path=str(report_path)
        )
        
        return report
    
    def generate_json_report(self, execution: TestExecution) -> Dict[str, Any]:
        """生成 JSON 测试报告"""
        summary = self._generate_summary(execution)
        
        report_data = {
            "execution_id": execution.id,
            "summary": summary,
            "results": [
                {
                    "test_id": result.test_id,
                    "test_name": result.test_name,
                    "status": result.status,
                    "response_time": result.response_time,
                    "status_code": result.status_code,
                    "error_message": result.error_message,
                    "assertions": [
                        {
                            "type": assertion.type,
                            "expected": assertion.expected,
                            "actual": assertion.actual,
                            "passed": assertion.passed,
                            "message": assertion.message
                        }
                        for assertion in result.assertions
                    ],
                    "executed_at": result.executed_at.isoformat()
                }
                for result in execution.results
            ],
            "generated_at": datetime.now().isoformat()
        }
        
        return report_data
    
    def _generate_summary(self, execution: TestExecution) -> Dict[str, Any]:
        """生成测试摘要"""
        duration = None
        if execution.start_time and execution.end_time:
            duration = (execution.end_time - execution.start_time).total_seconds()
        
        success_rate = 0
        if execution.total_tests > 0:
            success_rate = (execution.passed_tests / execution.total_tests) * 100
        
        return {
            "total_tests": execution.total_tests,
            "passed_tests": execution.passed_tests,
            "failed_tests": execution.failed_tests,
            "error_tests": execution.error_tests,
            "success_rate": round(success_rate, 2),
            "duration": duration,
            "start_time": execution.start_time.isoformat() if execution.start_time else None,
            "end_time": execution.end_time.isoformat() if execution.end_time else None,
            "status": execution.status
        }
    
    def _render_html_template(self, report_data: Dict[str, Any]) -> str:
        """渲染 HTML 模板"""
        template_str = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        .header h1 {
            margin: 0;
            font-size: 2.5em;
        }
        .summary {
            padding: 30px;
            border-bottom: 1px solid #eee;
        }
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        .summary-card {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            border-left: 4px solid #007bff;
        }
        .summary-card.success {
            border-left-color: #28a745;
        }
        .summary-card.failed {
            border-left-color: #dc3545;
        }
        .summary-card.error {
            border-left-color: #ffc107;
        }
        .summary-card h3 {
            margin: 0 0 10px 0;
            font-size: 2em;
            color: #333;
        }
        .summary-card p {
            margin: 0;
            color: #666;
        }
        .results {
            padding: 30px;
        }
        .test-item {
            border: 1px solid #ddd;
            border-radius: 8px;
            margin-bottom: 20px;
            overflow: hidden;
        }
        .test-header {
            padding: 15px 20px;
            background: #f8f9fa;
            border-bottom: 1px solid #ddd;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .test-name {
            font-weight: bold;
            font-size: 1.1em;
        }
        .test-status {
            padding: 5px 15px;
            border-radius: 20px;
            color: white;
            font-size: 0.9em;
        }
        .test-status.passed {
            background: #28a745;
        }
        .test-status.failed {
            background: #dc3545;
        }
        .test-status.error {
            background: #ffc107;
        }
        .test-details {
            padding: 20px;
        }
        .detail-row {
            display: flex;
            margin-bottom: 10px;
        }
        .detail-label {
            font-weight: bold;
            width: 120px;
            color: #666;
        }
        .detail-value {
            flex: 1;
        }
        .assertions {
            margin-top: 15px;
        }
        .assertion-item {
            padding: 10px;
            margin-bottom: 10px;
            border-radius: 5px;
            border-left: 4px solid #ddd;
        }
        .assertion-item.passed {
            background: #d4edda;
            border-left-color: #28a745;
        }
        .assertion-item.failed {
            background: #f8d7da;
            border-left-color: #dc3545;
        }
        .footer {
            padding: 20px;
            text-align: center;
            color: #666;
            border-top: 1px solid #eee;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{{ title }}</h1>
            <p>生成时间: {{ generated_at.strftime('%Y-%m-%d %H:%M:%S') }}</p>
        </div>
        
        <div class="summary">
            <h2>测试摘要</h2>
            <div class="summary-grid">
                <div class="summary-card">
                    <h3>{{ summary.total_tests }}</h3>
                    <p>总测试数</p>
                </div>
                <div class="summary-card success">
                    <h3>{{ summary.passed_tests }}</h3>
                    <p>通过</p>
                </div>
                <div class="summary-card failed">
                    <h3>{{ summary.failed_tests }}</h3>
                    <p>失败</p>
                </div>
                <div class="summary-card error">
                    <h3>{{ summary.error_tests }}</h3>
                    <p>错误</p>
                </div>
                <div class="summary-card">
                    <h3>{{ summary.success_rate }}%</h3>
                    <p>成功率</p>
                </div>
                <div class="summary-card">
                    <h3>{{ "%.2f"|format(summary.duration) if summary.duration else "N/A" }}s</h3>
                    <p>执行时间</p>
                </div>
            </div>
        </div>
        
        <div class="results">
            <h2>测试结果详情</h2>
            {% for result in execution.results %}
            <div class="test-item">
                <div class="test-header">
                    <div class="test-name">{{ result.test_name }}</div>
                    <div class="test-status {{ result.status }}">{{ result.status }}</div>
                </div>
                <div class="test-details">
                    <div class="detail-row">
                        <div class="detail-label">测试ID:</div>
                        <div class="detail-value">{{ result.test_id }}</div>
                    </div>
                    <div class="detail-row">
                        <div class="detail-label">响应时间:</div>
                        <div class="detail-value">{{ "%.2f"|format(result.response_time) }}ms</div>
                    </div>
                    {% if result.status_code %}
                    <div class="detail-row">
                        <div class="detail-label">状态码:</div>
                        <div class="detail-value">{{ result.status_code }}</div>
                    </div>
                    {% endif %}
                    {% if result.error_message %}
                    <div class="detail-row">
                        <div class="detail-label">错误信息:</div>
                        <div class="detail-value" style="color: #dc3545;">{{ result.error_message }}</div>
                    </div>
                    {% endif %}
                    {% if result.assertions %}
                    <div class="assertions">
                        <h4>断言结果:</h4>
                        {% for assertion in result.assertions %}
                        <div class="assertion-item {{ 'passed' if assertion.passed else 'failed' }}">
                            <strong>{{ assertion.type }}:</strong> {{ assertion.message }}
                            {% if assertion.expected %}
                            <br><small>期望: {{ assertion.expected }}, 实际: {{ assertion.actual }}</small>
                            {% endif %}
                        </div>
                        {% endfor %}
                    </div>
                    {% endif %}
                </div>
            </div>
            {% endfor %}
        </div>
        
        <div class="footer">
            <p>AI Agent 接口测试框架 - 报告生成时间: {{ generated_at.strftime('%Y-%m-%d %H:%M:%S') }}</p>
        </div>
    </div>
</body>
</html>
        """
        
        template = Template(template_str)
        return template.render(**report_data)
    
    def save_json_report(self, execution: TestExecution, filename: str = None) -> str:
        """保存 JSON 报告到文件"""
        if not filename:
            timestamp = int(datetime.now().timestamp())
            filename = f"test_report_{timestamp}.json"
        
        report_path = self.reports_dir / filename
        report_data = self.generate_json_report(execution)
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        return str(report_path)
