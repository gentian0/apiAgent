"""
HTTP 客户端工具
"""
import asyncio
import time
from datetime import datetime
from typing import Dict, Any, Optional, Tuple
import aiohttp
import requests
from models.test_case import TestCase, TestResult, TestStatus


class HTTPClient:
    """HTTP 客户端类"""
    
    def __init__(self, timeout: float = 30.0):
        self.timeout = timeout
        self.session = requests.Session()
    
    def execute_request(self, test_case: TestCase) -> TestResult:
        """执行 HTTP 请求"""
        start_time = time.time()
        
        try:
            # 准备请求参数
            kwargs = {
                'url': test_case.url,
                'timeout': test_case.timeout or self.timeout,
                'headers': test_case.headers or {}
            }
            
            # 添加请求数据
            if test_case.json_data:
                kwargs['json'] = test_case.json_data
            elif test_case.data:
                kwargs['data'] = test_case.data
            
            if test_case.params:
                kwargs['params'] = test_case.params
            
            # 执行请求
            response = self.session.request(
                method=test_case.method.value,
                **kwargs
            )
            
            response_time = (time.time() - start_time) * 1000  # 转换为毫秒
            
            return TestResult(
                test_id=test_case.id or 0,
                test_name=test_case.name,
                status=TestStatus.PASSED,
                response_time=response_time,
                status_code=response.status_code,
                response_body=response.text,
                response_headers=dict(response.headers),
                executed_at=datetime.now()
            )
            
        except requests.exceptions.Timeout:
            response_time = (time.time() - start_time) * 1000
            return TestResult(
                test_id=test_case.id or 0,
                test_name=test_case.name,
                status=TestStatus.ERROR,
                response_time=response_time,
                error_message="请求超时",
                executed_at=datetime.now()
            )
            
        except requests.exceptions.ConnectionError:
            response_time = (time.time() - start_time) * 1000
            return TestResult(
                test_id=test_case.id or 0,
                test_name=test_case.name,
                status=TestStatus.ERROR,
                response_time=response_time,
                error_message="连接错误",
                executed_at=datetime.now()
            )
            
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            return TestResult(
                test_id=test_case.id or 0,
                test_name=test_case.name,
                status=TestStatus.ERROR,
                response_time=response_time,
                error_message=str(e),
                executed_at=datetime.now()
            )


class AsyncHTTPClient:
    """异步 HTTP 客户端类"""
    
    def __init__(self, timeout: float = 30.0):
        self.timeout = aiohttp.ClientTimeout(total=timeout)
    
    async def execute_request(self, test_case: TestCase) -> TestResult:
        """异步执行 HTTP 请求"""
        start_time = time.time()
        
        try:
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                # 准备请求参数
                kwargs = {
                    'headers': test_case.headers or {}
                }
                
                # 添加请求数据
                if test_case.json_data:
                    kwargs['json'] = test_case.json_data
                elif test_case.data:
                    kwargs['data'] = test_case.data
                
                if test_case.params:
                    kwargs['params'] = test_case.params
                
                # 执行请求
                async with session.request(
                    method=test_case.method.value,
                    url=test_case.url,
                    **kwargs
                ) as response:
                    response_text = await response.text()
                    response_time = (time.time() - start_time) * 1000
                    
                    return TestResult(
                        test_id=test_case.id or 0,
                        test_name=test_case.name,
                        status=TestStatus.PASSED,
                        response_time=response_time,
                        status_code=response.status,
                        response_body=response_text,
                        response_headers=dict(response.headers),
                        executed_at=datetime.now()
                    )
                    
        except asyncio.TimeoutError:
            response_time = (time.time() - start_time) * 1000
            return TestResult(
                test_id=test_case.id or 0,
                test_name=test_case.name,
                status=TestStatus.ERROR,
                response_time=response_time,
                error_message="请求超时",
                executed_at=datetime.now()
            )
            
        except aiohttp.ClientError as e:
            response_time = (time.time() - start_time) * 1000
            return TestResult(
                test_id=test_case.id or 0,
                test_name=test_case.name,
                status=TestStatus.ERROR,
                response_time=response_time,
                error_message=f"客户端错误: {str(e)}",
                executed_at=datetime.now()
            )
            
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            return TestResult(
                test_id=test_case.id or 0,
                test_name=test_case.name,
                status=TestStatus.ERROR,
                response_time=response_time,
                error_message=str(e),
                executed_at=datetime.now()
            )
