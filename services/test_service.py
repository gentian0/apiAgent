"""
测试用例管理服务
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from models.test_case import TestCase, TestExecution, TestResult, TestStatus
from core.test_engine import TestEngine
from core.reporter import ReportGenerator


class TestService:
    """测试服务类"""
    
    def __init__(self):
        self.test_cases: Dict[int, TestCase] = {}
        self.executions: Dict[int, TestExecution] = {}
        self.next_test_id = 1
        self.next_execution_id = 1
        self.test_engine = TestEngine()
        self.report_generator = ReportGenerator()
    
    def create_test_case(self, test_case: TestCase) -> TestCase:
        """创建测试用例"""
        test_case.id = self.next_test_id
        test_case.created_at = datetime.now()
        test_case.updated_at = datetime.now()
        
        self.test_cases[self.next_test_id] = test_case
        self.next_test_id += 1
        
        return test_case
    
    def get_test_case(self, test_id: int) -> Optional[TestCase]:
        """获取测试用例"""
        return self.test_cases.get(test_id)
    
    def get_all_test_cases(self) -> List[TestCase]:
        """获取所有测试用例"""
        return list(self.test_cases.values())
    
    def update_test_case(self, test_id: int, test_case: TestCase) -> Optional[TestCase]:
        """更新测试用例"""
        if test_id not in self.test_cases:
            return None
        
        test_case.id = test_id
        test_case.created_at = self.test_cases[test_id].created_at
        test_case.updated_at = datetime.now()
        
        self.test_cases[test_id] = test_case
        return test_case
    
    def delete_test_case(self, test_id: int) -> bool:
        """删除测试用例"""
        if test_id in self.test_cases:
            del self.test_cases[test_id]
            return True
        return False
    
    def execute_test(self, test_id: int) -> Optional[TestResult]:
        """执行单个测试用例"""
        test_case = self.get_test_case(test_id)
        if not test_case:
            return None
        
        return self.test_engine.execute_test(test_case)
    
    def execute_tests(self, test_ids: List[int]) -> TestExecution:
        """执行多个测试用例"""
        test_cases = []
        for test_id in test_ids:
            test_case = self.get_test_case(test_id)
            if test_case:
                test_cases.append(test_case)
        
        if not test_cases:
            return TestExecution(test_ids=test_ids, status="error")
        
        execution = self.test_engine.execute_tests(test_cases)
        execution.id = self.next_execution_id
        self.executions[self.next_execution_id] = execution
        self.next_execution_id += 1
        
        return execution
    
    def get_execution(self, execution_id: int) -> Optional[TestExecution]:
        """获取执行结果"""
        return self.executions.get(execution_id)
    
    def get_all_executions(self) -> List[TestExecution]:
        """获取所有执行结果"""
        return list(self.executions.values())
    
    def generate_report(self, execution_id: int, title: str = None) -> Optional[Dict[str, Any]]:
        """生成测试报告"""
        execution = self.get_execution(execution_id)
        if not execution:
            return None
        
        if not title:
            title = f"测试执行报告 #{execution_id}"
        
        report = self.report_generator.generate_html_report(execution, title)
        
        return {
            "report_id": report.id,
            "execution_id": execution_id,
            "title": report.title,
            "summary": report.summary,
            "report_path": report.report_path,
            "generated_at": report.generated_at
        }
    
    def get_execution_summary(self, execution_id: int) -> Optional[Dict[str, Any]]:
        """获取执行摘要"""
        execution = self.get_execution(execution_id)
        if not execution:
            return None
        
        return self.test_engine.get_execution_summary(execution)
    
    def search_test_cases(self, keyword: str) -> List[TestCase]:
        """搜索测试用例"""
        keyword = keyword.lower()
        results = []
        
        for test_case in self.test_cases.values():
            if (keyword in test_case.name.lower() or 
                (test_case.description and keyword in test_case.description.lower()) or
                keyword in test_case.url.lower()):
                results.append(test_case)
        
        return results
    
    def get_test_statistics(self) -> Dict[str, Any]:
        """获取测试统计信息"""
        total_tests = len(self.test_cases)
        total_executions = len(self.executions)
        
        if total_executions == 0:
            return {
                "total_tests": total_tests,
                "total_executions": total_executions,
                "average_success_rate": 0,
                "total_execution_time": 0
            }
        
        total_passed = sum(exec.passed_tests for exec in self.executions.values())
        total_failed = sum(exec.failed_tests for exec in self.executions.values())
        total_error = sum(exec.error_tests for exec in self.executions.values())
        total_tests_executed = total_passed + total_failed + total_error
        
        average_success_rate = (total_passed / total_tests_executed * 100) if total_tests_executed > 0 else 0
        
        total_execution_time = 0
        for exec in self.executions.values():
            if exec.start_time and exec.end_time:
                total_execution_time += (exec.end_time - exec.start_time).total_seconds()
        
        return {
            "total_tests": total_tests,
            "total_executions": total_executions,
            "total_passed": total_passed,
            "total_failed": total_failed,
            "total_error": total_error,
            "average_success_rate": round(average_success_rate, 2),
            "total_execution_time": round(total_execution_time, 2)
        }
