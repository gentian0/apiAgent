"""
测试执行引擎
"""
import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
from models.test_case import TestCase, TestResult, TestExecution, TestStatus
from utils.http_client import HTTPClient, AsyncHTTPClient
from core.assertion import AssertionEngine


class TestEngine:
    """测试执行引擎"""
    
    def __init__(self, use_async: bool = False):
        self.use_async = use_async
        self.http_client = AsyncHTTPClient() if use_async else HTTPClient()
        self.assertion_engine = AssertionEngine()
    
    def execute_test(self, test_case: TestCase) -> TestResult:
        """执行单个测试用例"""
        # 执行 HTTP 请求
        if self.use_async:
            test_result = asyncio.run(self.http_client.execute_request(test_case))
        else:
            test_result = self.http_client.execute_request(test_case)
        
        # 执行断言
        if test_result.status == TestStatus.PASSED and test_case.assertions:
            executed_assertions = self.assertion_engine.execute_assertions(
                test_result, test_case.assertions
            )
            test_result.assertions = executed_assertions
            
            # 检查是否有失败的断言
            failed_assertions = [a for a in executed_assertions if not a.passed]
            if failed_assertions:
                test_result.status = TestStatus.FAILED
                test_result.error_message = f"{len(failed_assertions)} 个断言失败"
        
        return test_result
    
    def execute_tests(self, test_cases: List[TestCase]) -> TestExecution:
        """执行多个测试用例"""
        execution = TestExecution(
            test_ids=[tc.id for tc in test_cases if tc.id],
            start_time=datetime.now(),
            total_tests=len(test_cases)
        )
        
        results = []
        
        for test_case in test_cases:
            try:
                result = self.execute_test(test_case)
                results.append(result)
                
                # 更新统计
                if result.status == TestStatus.PASSED:
                    execution.passed_tests += 1
                elif result.status == TestStatus.FAILED:
                    execution.failed_tests += 1
                else:
                    execution.error_tests += 1
                    
            except Exception as e:
                error_result = TestResult(
                    test_id=test_case.id or 0,
                    test_name=test_case.name,
                    status=TestStatus.ERROR,
                    response_time=0,
                    error_message=str(e),
                    executed_at=datetime.now()
                )
                results.append(error_result)
                execution.error_tests += 1
        
        execution.results = results
        execution.end_time = datetime.now()
        execution.status = "completed"
        
        return execution
    
    async def execute_tests_async(self, test_cases: List[TestCase]) -> TestExecution:
        """异步执行多个测试用例"""
        execution = TestExecution(
            test_ids=[tc.id for tc in test_cases if tc.id],
            start_time=datetime.now(),
            total_tests=len(test_cases)
        )
        
        # 创建异步任务
        tasks = []
        for test_case in test_cases:
            task = self._execute_single_test_async(test_case)
            tasks.append(task)
        
        # 并发执行所有测试
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 处理结果
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                error_result = TestResult(
                    test_id=test_cases[i].id or 0,
                    test_name=test_cases[i].name,
                    status=TestStatus.ERROR,
                    response_time=0,
                    error_message=str(result),
                    executed_at=datetime.now()
                )
                results[i] = error_result
                execution.error_tests += 1
            else:
                if result.status == TestStatus.PASSED:
                    execution.passed_tests += 1
                elif result.status == TestStatus.FAILED:
                    execution.failed_tests += 1
                else:
                    execution.error_tests += 1
        
        execution.results = results
        execution.end_time = datetime.now()
        execution.status = "completed"
        
        return execution
    
    async def _execute_single_test_async(self, test_case: TestCase) -> TestResult:
        """异步执行单个测试用例"""
        # 执行 HTTP 请求
        test_result = await self.http_client.execute_request(test_case)
        
        # 执行断言
        if test_result.status == TestStatus.PASSED and test_case.assertions:
            executed_assertions = self.assertion_engine.execute_assertions(
                test_result, test_case.assertions
            )
            test_result.assertions = executed_assertions
            
            # 检查是否有失败的断言
            failed_assertions = [a for a in executed_assertions if not a.passed]
            if failed_assertions:
                test_result.status = TestStatus.FAILED
                test_result.error_message = f"{len(failed_assertions)} 个断言失败"
        
        return test_result
    
    def get_execution_summary(self, execution: TestExecution) -> Dict[str, Any]:
        """获取执行摘要"""
        duration = None
        if execution.start_time and execution.end_time:
            duration = (execution.end_time - execution.start_time).total_seconds()
        
        return {
            "execution_id": execution.id,
            "total_tests": execution.total_tests,
            "passed_tests": execution.passed_tests,
            "failed_tests": execution.failed_tests,
            "error_tests": execution.error_tests,
            "success_rate": (execution.passed_tests / execution.total_tests * 100) if execution.total_tests > 0 else 0,
            "duration": duration,
            "start_time": execution.start_time,
            "end_time": execution.end_time,
            "status": execution.status
        }
