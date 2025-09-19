"""
AI 服务模块
"""
import json
from typing import List, Dict, Any, Optional
from models.test_case import TestCase, HttpMethod, AssertionType, Assertion, AITestGenerationRequest, AITestGenerationResponse


class AIService:
    """AI 服务类"""
    
    def __init__(self):
        self.openai_client = None
        # 尝试初始化 OpenAI 客户端
        try:
            import openai
            self.openai_client = openai.OpenAI()
        except ImportError:
            print("警告: 未安装 openai 库，AI 功能将不可用")
        except Exception as e:
            print(f"警告: OpenAI 客户端初始化失败: {e}")
    
    def generate_test_cases(self, request: AITestGenerationRequest) -> AITestGenerationResponse:
        """通过自然语言生成测试用例"""
        if not self.openai_client:
            return self._generate_test_cases_fallback(request)
        
        try:
            prompt = self._build_generation_prompt(request)
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "你是一个专业的接口测试工程师，擅长生成高质量的API测试用例。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            content = response.choices[0].message.content
            return self._parse_ai_response(content, request)
            
        except Exception as e:
            print(f"AI 生成失败，使用备用方案: {e}")
            return self._generate_test_cases_fallback(request)
    
    def _build_generation_prompt(self, request: AITestGenerationRequest) -> str:
        """构建生成提示词"""
        prompt = f"""
请根据以下描述生成接口测试用例：

描述: {request.description}

"""
        
        if request.api_spec:
            prompt += f"""
API 规范:
{json.dumps(request.api_spec, ensure_ascii=False, indent=2)}

"""
        
        if request.examples:
            prompt += f"""
示例数据:
{json.dumps(request.examples, ensure_ascii=False, indent=2)}

"""
        
        if request.constraints:
            prompt += f"""
约束条件:
{', '.join(request.constraints)}

"""
        
        prompt += """
请生成3-5个测试用例，包括：
1. 正常场景测试
2. 边界条件测试
3. 异常场景测试

每个测试用例应包含：
- 测试名称
- 描述
- HTTP方法
- URL
- 请求头
- 请求体（如需要）
- 断言规则

请以JSON格式返回结果。
"""
        
        return prompt
    
    def _parse_ai_response(self, content: str, request: AITestGenerationRequest) -> AITestGenerationResponse:
        """解析AI响应"""
        try:
            # 尝试提取JSON部分
            start_idx = content.find('[')
            end_idx = content.rfind(']') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = content[start_idx:end_idx]
                test_data = json.loads(json_str)
            else:
                # 如果没有找到JSON，使用备用方案
                return self._generate_test_cases_fallback(request)
            
            test_cases = []
            for item in test_data:
                test_case = self._create_test_case_from_data(item)
                if test_case:
                    test_cases.append(test_case)
            
            return AITestGenerationResponse(
                test_cases=test_cases,
                suggestions=["AI生成的测试用例，请根据实际情况调整"],
                confidence=0.8
            )
            
        except Exception as e:
            print(f"解析AI响应失败: {e}")
            return self._generate_test_cases_fallback(request)
    
    def _create_test_case_from_data(self, data: Dict[str, Any]) -> Optional[TestCase]:
        """从数据创建测试用例"""
        try:
            # 解析HTTP方法
            method_str = data.get('method', 'GET').upper()
            method = HttpMethod(method_str) if method_str in [m.value for m in HttpMethod] else HttpMethod.GET
            
            # 创建断言
            assertions = []
            if 'assertions' in data:
                for assertion_data in data['assertions']:
                    assertion = self._create_assertion_from_data(assertion_data)
                    if assertion:
                        assertions.append(assertion)
            
            test_case = TestCase(
                name=data.get('name', 'AI生成的测试用例'),
                description=data.get('description', ''),
                method=method,
                url=data.get('url', ''),
                headers=data.get('headers'),
                params=data.get('params'),
                data=data.get('data'),
                json_data=data.get('json_data'),
                assertions=assertions
            )
            
            return test_case
            
        except Exception as e:
            print(f"创建测试用例失败: {e}")
            return None
    
    def _create_assertion_from_data(self, data: Dict[str, Any]) -> Optional[Assertion]:
        """从数据创建断言"""
        try:
            assertion_type = AssertionType(data.get('type', 'status_code'))
            
            assertion = Assertion(
                type=assertion_type,
                expected=data.get('expected'),
                path=data.get('path'),
                max_time=data.get('max_time')
            )
            
            return assertion
            
        except Exception as e:
            print(f"创建断言失败: {e}")
            return None
    
    def _generate_test_cases_fallback(self, request: AITestGenerationRequest) -> AITestGenerationResponse:
        """备用测试用例生成方案"""
        # 基于描述生成基本的测试用例
        test_cases = []
        
        # 生成基本的GET测试
        if "获取" in request.description or "查询" in request.description or "列表" in request.description:
            test_case = TestCase(
                name=f"测试{request.description}",
                description=f"测试{request.description}的基本功能",
                method=HttpMethod.GET,
                url="https://api.example.com/test",
                assertions=[
                    Assertion(type=AssertionType.STATUS_CODE, expected=200),
                    Assertion(type=AssertionType.RESPONSE_TIME, max_time=1000)
                ]
            )
            test_cases.append(test_case)
        
        # 生成POST测试
        if "创建" in request.description or "添加" in request.description or "提交" in request.description:
            test_case = TestCase(
                name=f"测试{request.description}",
                description=f"测试{request.description}的基本功能",
                method=HttpMethod.POST,
                url="https://api.example.com/test",
                json_data={"test": "data"},
                headers={"Content-Type": "application/json"},
                assertions=[
                    Assertion(type=AssertionType.STATUS_CODE, expected=201),
                    Assertion(type=AssertionType.RESPONSE_TIME, max_time=2000)
                ]
            )
            test_cases.append(test_case)
        
        # 如果没有匹配到特定模式，生成通用测试用例
        if not test_cases:
            test_case = TestCase(
                name=f"测试{request.description}",
                description=f"测试{request.description}的基本功能",
                method=HttpMethod.GET,
                url="https://api.example.com/test",
                assertions=[
                    Assertion(type=AssertionType.STATUS_CODE, expected=200),
                    Assertion(type=AssertionType.RESPONSE_TIME, max_time=1000)
                ]
            )
            test_cases.append(test_case)
        
        return AITestGenerationResponse(
            test_cases=test_cases,
            suggestions=[
                "这是基于关键词生成的测试用例，请根据实际API调整URL和参数",
                "建议添加更多边界条件和异常场景的测试",
                "请验证断言规则是否符合实际需求"
            ],
            confidence=0.6
        )
    
    def analyze_response(self, response_data: Dict[str, Any]) -> List[str]:
        """分析响应并建议断言"""
        suggestions = []
        
        if 'status_code' in response_data:
            status_code = response_data['status_code']
            if status_code == 200:
                suggestions.append("建议添加状态码断言: 期望 200")
            elif status_code == 201:
                suggestions.append("建议添加状态码断言: 期望 201")
            elif status_code >= 400:
                suggestions.append(f"建议添加状态码断言: 期望 {status_code}")
        
        if 'response_time' in response_data:
            response_time = response_data['response_time']
            if response_time > 1000:
                suggestions.append(f"建议添加响应时间断言: 最大 {response_time}ms")
            else:
                suggestions.append("建议添加响应时间断言: 最大 1000ms")
        
        if 'response_body' in response_data:
            body = response_data['response_body']
            if isinstance(body, str):
                if 'success' in body.lower():
                    suggestions.append("建议添加JSON路径断言: $.success = true")
                if 'error' in body.lower():
                    suggestions.append("建议添加包含断言: 包含 'error'")
                if 'data' in body.lower():
                    suggestions.append("建议添加JSON路径断言: $.data 存在")
        
        return suggestions
    
    def optimize_test_case(self, test_case: TestCase) -> List[str]:
        """优化测试用例建议"""
        suggestions = []
        
        # 检查URL
        if not test_case.url.startswith(('http://', 'https://')):
            suggestions.append("建议使用完整的URL地址")
        
        # 检查断言
        if not test_case.assertions:
            suggestions.append("建议添加基本的断言规则")
        else:
            has_status_assertion = any(a.type == AssertionType.STATUS_CODE for a in test_case.assertions)
            if not has_status_assertion:
                suggestions.append("建议添加状态码断言")
            
            has_time_assertion = any(a.type == AssertionType.RESPONSE_TIME for a in test_case.assertions)
            if not has_time_assertion:
                suggestions.append("建议添加响应时间断言")
        
        # 检查请求头
        if test_case.method in [HttpMethod.POST, HttpMethod.PUT, HttpMethod.PATCH]:
            if not test_case.headers or 'Content-Type' not in test_case.headers:
                suggestions.append("建议添加 Content-Type 请求头")
        
        # 检查超时设置
        if not test_case.timeout or test_case.timeout > 30:
            suggestions.append("建议设置合理的超时时间（如10-30秒）")
        
        return suggestions
