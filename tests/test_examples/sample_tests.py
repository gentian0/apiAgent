"""
示例测试用例
"""
import json
from datetime import datetime
from models.test_case import TestCase, HttpMethod, AssertionType, Assertion


def create_sample_test_cases():
    """创建示例测试用例"""
    
    # 示例1: 用户登录测试
    login_test = TestCase(
        name="用户登录测试",
        description="测试用户登录接口的基本功能",
        method=HttpMethod.POST,
        url="https://api.example.com/auth/login",
        headers={
            "Content-Type": "application/json",
            "User-Agent": "AI-Agent-Test-Framework/1.0"
        },
        json_data={
            "username": "testuser",
            "password": "testpass123"
        },
        assertions=[
            Assertion(type=AssertionType.STATUS_CODE, expected=200),
            Assertion(type=AssertionType.RESPONSE_TIME, max_time=2000),
            Assertion(type=AssertionType.JSON_PATH, path="$.success", expected=True),
            Assertion(type=AssertionType.JSON_PATH, path="$.data.token", expected=None)  # 检查token存在
        ],
        timeout=10.0
    )
    
    # 示例2: 获取用户信息测试
    user_info_test = TestCase(
        name="获取用户信息测试",
        description="测试获取用户信息的接口",
        method=HttpMethod.GET,
        url="https://api.example.com/users/profile",
        headers={
            "Authorization": "Bearer ${token}",
            "User-Agent": "AI-Agent-Test-Framework/1.0"
        },
        assertions=[
            Assertion(type=AssertionType.STATUS_CODE, expected=200),
            Assertion(type=AssertionType.RESPONSE_TIME, max_time=1000),
            Assertion(type=AssertionType.JSON_PATH, path="$.data.username", expected="testuser"),
            Assertion(type=AssertionType.CONTAINS, expected="email")
        ],
        timeout=10.0
    )
    
    # 示例3: 创建用户测试
    create_user_test = TestCase(
        name="创建用户测试",
        description="测试创建新用户的接口",
        method=HttpMethod.POST,
        url="https://api.example.com/users",
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer ${token}"
        },
        json_data={
            "username": "${username}",
            "email": "${email}",
            "password": "${password}"
        },
        assertions=[
            Assertion(type=AssertionType.STATUS_CODE, expected=201),
            Assertion(type=AssertionType.RESPONSE_TIME, max_time=3000),
            Assertion(type=AssertionType.JSON_PATH, path="$.success", expected=True),
            Assertion(type=AssertionType.JSON_PATH, path="$.data.id", expected=None)  # 检查ID存在
        ],
        timeout=15.0
    )
    
    # 示例4: 错误场景测试
    invalid_login_test = TestCase(
        name="无效登录测试",
        description="测试使用无效凭据登录的错误处理",
        method=HttpMethod.POST,
        url="https://api.example.com/auth/login",
        headers={
            "Content-Type": "application/json"
        },
        json_data={
            "username": "invaliduser",
            "password": "wrongpassword"
        },
        assertions=[
            Assertion(type=AssertionType.STATUS_CODE, expected=401),
            Assertion(type=AssertionType.RESPONSE_TIME, max_time=2000),
            Assertion(type=AssertionType.JSON_PATH, path="$.success", expected=False),
            Assertion(type=AssertionType.CONTAINS, expected="error")
        ],
        timeout=10.0
    )
    
    # 示例5: 性能测试
    performance_test = TestCase(
        name="API性能测试",
        description="测试API的响应时间性能",
        method=HttpMethod.GET,
        url="https://api.example.com/health",
        assertions=[
            Assertion(type=AssertionType.STATUS_CODE, expected=200),
            Assertion(type=AssertionType.RESPONSE_TIME, max_time=500),  # 要求500ms内响应
            Assertion(type=AssertionType.CONTAINS, expected="healthy")
        ],
        timeout=5.0
    )
    
    return [
        login_test,
        user_info_test,
        create_user_test,
        invalid_login_test,
        performance_test
    ]


def create_sample_data():
    """创建示例测试数据"""
    
    # Excel 数据示例
    excel_data = [
        {"username": "user1", "email": "user1@example.com", "password": "pass123"},
        {"username": "user2", "email": "user2@example.com", "password": "pass456"},
        {"username": "user3", "email": "user3@example.com", "password": "pass789"}
    ]
    
    # JSON 数据示例
    json_data = {
        "test_scenarios": [
            {
                "name": "正常登录",
                "username": "validuser",
                "password": "validpass",
                "expected_status": 200
            },
            {
                "name": "用户名错误",
                "username": "invaliduser",
                "password": "validpass",
                "expected_status": 401
            },
            {
                "name": "密码错误",
                "username": "validuser",
                "password": "invalidpass",
                "expected_status": 401
            }
        ]
    }
    
    return {
        "excel_data": excel_data,
        "json_data": json_data
    }


if __name__ == "__main__":
    # 创建示例测试用例
    test_cases = create_sample_test_cases()
    
    print("示例测试用例:")
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. {test_case.name}")
        print(f"   描述: {test_case.description}")
        print(f"   方法: {test_case.method}")
        print(f"   URL: {test_case.url}")
        print(f"   断言数量: {len(test_case.assertions)}")
    
    # 创建示例数据
    sample_data = create_sample_data()
    print(f"\n示例数据:")
    print(f"Excel 数据行数: {len(sample_data['excel_data'])}")
    print(f"JSON 测试场景数: {len(sample_data['json_data']['test_scenarios'])}")
