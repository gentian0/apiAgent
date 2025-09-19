"""
API 使用示例
"""
import requests
import json
from typing import Dict, Any


class APITestClient:
    """API测试客户端"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def create_test_case(self, test_case_data: Dict[str, Any]) -> Dict[str, Any]:
        """创建测试用例"""
        response = self.session.post(
            f"{self.base_url}/api/tests/",
            json=test_case_data
        )
        response.raise_for_status()
        return response.json()
    
    def get_test_cases(self) -> list:
        """获取所有测试用例"""
        response = self.session.get(f"{self.base_url}/api/tests/")
        response.raise_for_status()
        return response.json()
    
    def execute_test(self, test_id: int) -> Dict[str, Any]:
        """执行单个测试用例"""
        response = self.session.get(f"{self.base_url}/api/tests/{test_id}/execute")
        response.raise_for_status()
        return response.json()
    
    def execute_tests(self, test_ids: list) -> Dict[str, Any]:
        """执行多个测试用例"""
        response = self.session.post(
            f"{self.base_url}/api/tests/execute",
            json=test_ids
        )
        response.raise_for_status()
        return response.json()
    
    def generate_ai_test(self, description: str) -> Dict[str, Any]:
        """使用AI生成测试用例"""
        response = self.session.post(
            f"{self.base_url}/api/ai/generate-test",
            json={"description": description}
        )
        response.raise_for_status()
        return response.json()
    
    def get_reports(self) -> list:
        """获取测试报告列表"""
        response = self.session.get(f"{self.base_url}/api/reports/")
        response.raise_for_status()
        return response.json()
    
    def generate_report(self, execution_id: int) -> Dict[str, Any]:
        """生成测试报告"""
        response = self.session.post(
            f"{self.base_url}/api/reports/{execution_id}/generate"
        )
        response.raise_for_status()
        return response.json()


def demo_basic_usage():
    """基本使用示例"""
    print("=== AI Agent 接口测试框架使用示例 ===\n")
    
    client = APITestClient()
    
    # 1. 创建测试用例
    print("1. 创建测试用例...")
    test_case = {
        "name": "示例API测试",
        "description": "测试示例API的基本功能",
        "method": "GET",
        "url": "https://httpbin.org/get",
        "headers": {
            "User-Agent": "AI-Agent-Test-Framework"
        },
        "assertions": [
            {"type": "status_code", "expected": 200},
            {"type": "response_time", "max_time": 1000}
        ]
    }
    
    try:
        created_test = client.create_test_case(test_case)
        test_id = created_test["id"]
        print(f"   测试用例创建成功，ID: {test_id}")
    except Exception as e:
        print(f"   创建失败: {e}")
        return
    
    # 2. 执行测试
    print("\n2. 执行测试...")
    try:
        result = client.execute_test(test_id)
        print(f"   测试状态: {result['status']}")
        print(f"   响应时间: {result['response_time']:.2f}ms")
        print(f"   状态码: {result.get('status_code', 'N/A')}")
    except Exception as e:
        print(f"   执行失败: {e}")
    
    # 3. 获取测试用例列表
    print("\n3. 获取测试用例列表...")
    try:
        tests = client.get_test_cases()
        print(f"   共有 {len(tests)} 个测试用例")
        for test in tests[:3]:  # 只显示前3个
            print(f"   - {test['name']} (ID: {test['id']})")
    except Exception as e:
        print(f"   获取失败: {e}")


def demo_ai_generation():
    """AI生成测试用例示例"""
    print("\n=== AI 测试用例生成示例 ===\n")
    
    client = APITestClient()
    
    # AI生成测试用例
    descriptions = [
        "测试用户注册接口，验证用户名重复时的错误处理",
        "测试商品列表API的分页功能",
        "测试文件上传接口的大小限制"
    ]
    
    for i, description in enumerate(descriptions, 1):
        print(f"{i}. 生成测试用例: {description}")
        try:
            ai_response = client.generate_ai_test(description)
            test_cases = ai_response["test_cases"]
            print(f"   生成了 {len(test_cases)} 个测试用例")
            
            for j, test_case in enumerate(test_cases[:2], 1):  # 只显示前2个
                print(f"   - {test_case['name']}")
                print(f"     方法: {test_case['method']}")
                print(f"     URL: {test_case['url']}")
                print(f"     断言数: {len(test_case['assertions'])}")
            
            print(f"   建议: {ai_response['suggestions'][0]}")
            
        except Exception as e:
            print(f"   AI生成失败: {e}")
        
        print()


def demo_batch_execution():
    """批量执行测试示例"""
    print("\n=== 批量执行测试示例 ===\n")
    
    client = APITestClient()
    
    # 创建多个测试用例
    test_cases = [
        {
            "name": "健康检查测试",
            "description": "测试API健康状态",
            "method": "GET",
            "url": "https://httpbin.org/status/200",
            "assertions": [{"type": "status_code", "expected": 200}]
        },
        {
            "name": "延迟测试",
            "description": "测试API响应时间",
            "method": "GET",
            "url": "https://httpbin.org/delay/1",
            "assertions": [
                {"type": "status_code", "expected": 200},
                {"type": "response_time", "max_time": 2000}
            ]
        },
        {
            "name": "JSON响应测试",
            "description": "测试JSON响应格式",
            "method": "GET",
            "url": "https://httpbin.org/json",
            "assertions": [
                {"type": "status_code", "expected": 200},
                {"type": "contains", "expected": "slideshow"}
            ]
        }
    ]
    
    test_ids = []
    
    print("1. 创建测试用例...")
    for test_case in test_cases:
        try:
            created = client.create_test_case(test_case)
            test_ids.append(created["id"])
            print(f"   - {test_case['name']} (ID: {created['id']})")
        except Exception as e:
            print(f"   - {test_case['name']} 创建失败: {e}")
    
    if test_ids:
        print(f"\n2. 批量执行 {len(test_ids)} 个测试用例...")
        try:
            execution = client.execute_tests(test_ids)
            print(f"   执行ID: {execution['id']}")
            print(f"   总测试数: {execution['total_tests']}")
            print(f"   通过: {execution['passed_tests']}")
            print(f"   失败: {execution['failed_tests']}")
            print(f"   错误: {execution['error_tests']}")
            
            # 生成报告
            print(f"\n3. 生成测试报告...")
            report = client.generate_report(execution['id'])
            print(f"   报告ID: {report['report_id']}")
            print(f"   报告路径: {report['report_path']}")
            
        except Exception as e:
            print(f"   批量执行失败: {e}")


def demo_data_driven():
    """数据驱动测试示例"""
    print("\n=== 数据驱动测试示例 ===\n")
    
    client = APITestClient()
    
    # 创建数据驱动的测试用例
    data_driven_test = {
        "name": "用户登录数据驱动测试",
        "description": "使用不同数据测试用户登录",
        "method": "POST",
        "url": "https://httpbin.org/post",
        "headers": {
            "Content-Type": "application/json"
        },
        "json_data": {
            "username": "${username}",
            "password": "${password}"
        },
        "assertions": [
            {"type": "status_code", "expected": 200},
            {"type": "response_time", "max_time": 2000}
        ],
        "data_source": "login_data.json"
    }
    
    print("1. 创建数据驱动测试用例...")
    try:
        created = client.create_test_case(data_driven_test)
        test_id = created["id"]
        print(f"   测试用例创建成功，ID: {test_id}")
        print(f"   数据源: {data_driven_test['data_source']}")
        print("   注意: 实际使用时需要先上传数据文件")
        
    except Exception as e:
        print(f"   创建失败: {e}")


if __name__ == "__main__":
    print("AI Agent 接口测试框架 - API 使用示例")
    print("=" * 50)
    
    # 检查服务是否运行
    try:
        client = APITestClient()
        response = requests.get(f"{client.base_url}/health")
        if response.status_code == 200:
            print("✅ 服务运行正常\n")
        else:
            print("❌ 服务状态异常\n")
    except Exception as e:
        print(f"❌ 无法连接到服务: {e}")
        print("请确保服务已启动: python main.py\n")
        exit(1)
    
    # 运行示例
    demo_basic_usage()
    demo_ai_generation()
    demo_batch_execution()
    demo_data_driven()
    
    print("\n" + "=" * 50)
    print("示例演示完成！")
    print("更多功能请访问: http://localhost:8000/docs")
