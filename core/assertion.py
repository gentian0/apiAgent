"""
断言处理模块
"""
import json
import re
from typing import Any, List, Dict
from models.test_case import Assertion, AssertionType, TestResult, TestStatus


class AssertionEngine:
    """断言引擎"""
    
    def __init__(self):
        self.assertion_handlers = {
            AssertionType.STATUS_CODE: self._assert_status_code,
            AssertionType.RESPONSE_TIME: self._assert_response_time,
            AssertionType.JSON_PATH: self._assert_json_path,
            AssertionType.CONTAINS: self._assert_contains,
            AssertionType.EQUALS: self._assert_equals,
            AssertionType.REGEX: self._assert_regex,
            AssertionType.HEADER: self._assert_header,
        }
    
    def execute_assertions(self, test_result: TestResult, assertions: List[Assertion]) -> List[Assertion]:
        """执行所有断言"""
        executed_assertions = []
        
        for assertion in assertions:
            try:
                handler = self.assertion_handlers.get(assertion.type)
                if not handler:
                    assertion.passed = False
                    assertion.message = f"不支持的断言类型: {assertion.type}"
                    executed_assertions.append(assertion)
                    continue
                
                assertion.passed, assertion.actual, assertion.message = handler(test_result, assertion)
                executed_assertions.append(assertion)
                
            except Exception as e:
                assertion.passed = False
                assertion.message = f"断言执行错误: {str(e)}"
                assertion.actual = None
                executed_assertions.append(assertion)
        
        return executed_assertions
    
    def _assert_status_code(self, test_result: TestResult, assertion: Assertion) -> tuple[bool, Any, str]:
        """断言状态码"""
        actual = test_result.status_code
        expected = assertion.expected
        
        if actual == expected:
            return True, actual, f"状态码断言通过: {actual}"
        else:
            return False, actual, f"状态码断言失败: 期望 {expected}, 实际 {actual}"
    
    def _assert_response_time(self, test_result: TestResult, assertion: Assertion) -> tuple[bool, Any, str]:
        """断言响应时间"""
        actual = test_result.response_time
        max_time = assertion.max_time or assertion.expected
        
        if actual <= max_time:
            return True, actual, f"响应时间断言通过: {actual}ms <= {max_time}ms"
        else:
            return False, actual, f"响应时间断言失败: {actual}ms > {max_time}ms"
    
    def _assert_json_path(self, test_result: TestResult, assertion: Assertion) -> tuple[bool, Any, str]:
        """断言 JSON 路径"""
        if not test_result.response_body:
            return False, None, "响应体为空"
        
        try:
            response_data = json.loads(test_result.response_body)
            path = assertion.path or "$"
            
            # 简单的 JSON 路径解析
            actual = self._get_json_value(response_data, path)
            expected = assertion.expected
            
            if actual == expected:
                return True, actual, f"JSON路径断言通过: {path} = {actual}"
            else:
                return False, actual, f"JSON路径断言失败: {path} 期望 {expected}, 实际 {actual}"
                
        except json.JSONDecodeError:
            return False, None, "响应体不是有效的 JSON 格式"
        except Exception as e:
            return False, None, f"JSON路径解析错误: {str(e)}"
    
    def _assert_contains(self, test_result: TestResult, assertion: Assertion) -> tuple[bool, Any, str]:
        """断言包含内容"""
        if not test_result.response_body:
            return False, None, "响应体为空"
        
        actual = test_result.response_body
        expected = str(assertion.expected)
        
        if expected in actual:
            return True, actual, f"包含断言通过: 响应包含 '{expected}'"
        else:
            return False, actual, f"包含断言失败: 响应不包含 '{expected}'"
    
    def _assert_equals(self, test_result: TestResult, assertion: Assertion) -> tuple[bool, Any, str]:
        """断言相等"""
        actual = test_result.response_body
        expected = assertion.expected
        
        if actual == expected:
            return True, actual, f"相等断言通过: {actual}"
        else:
            return False, actual, f"相等断言失败: 期望 '{expected}', 实际 '{actual}'"
    
    def _assert_regex(self, test_result: TestResult, assertion: Assertion) -> tuple[bool, Any, str]:
        """断言正则表达式"""
        if not test_result.response_body:
            return False, None, "响应体为空"
        
        actual = test_result.response_body
        pattern = assertion.expected
        
        try:
            if re.search(pattern, actual):
                return True, actual, f"正则断言通过: 匹配模式 '{pattern}'"
            else:
                return False, actual, f"正则断言失败: 不匹配模式 '{pattern}'"
        except re.error as e:
            return False, actual, f"正则表达式错误: {str(e)}"
    
    def _assert_header(self, test_result: TestResult, assertion: Assertion) -> tuple[bool, Any, str]:
        """断言响应头"""
        if not test_result.response_headers:
            return False, None, "响应头为空"
        
        header_name = assertion.path or assertion.expected
        actual = test_result.response_headers.get(header_name)
        expected = assertion.expected
        
        if actual == expected:
            return True, actual, f"响应头断言通过: {header_name} = {actual}"
        else:
            return False, actual, f"响应头断言失败: {header_name} 期望 '{expected}', 实际 '{actual}'"
    
    def _get_json_value(self, data: Any, path: str) -> Any:
        """获取 JSON 路径对应的值"""
        if path == "$":
            return data
        
        # 简单的路径解析，支持 . 分隔的键名
        keys = path.lstrip("$.").split(".")
        current = data
        
        for key in keys:
            if isinstance(current, dict):
                current = current.get(key)
            elif isinstance(current, list):
                try:
                    index = int(key)
                    current = current[index]
                except (ValueError, IndexError):
                    return None
            else:
                return None
            
            if current is None:
                break
        
        return current
