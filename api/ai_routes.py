"""
AI 相关 API 路由
"""
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException
from models.test_case import AITestGenerationRequest, AITestGenerationResponse
from services.ai_service import AIService

router = APIRouter(prefix="/api/ai", tags=["AI 智能功能"])

# 创建AI服务实例
ai_service = AIService()


@router.post("/generate-test", response_model=AITestGenerationResponse, summary="AI生成测试用例")
async def generate_test_cases(request: AITestGenerationRequest):
    """通过自然语言描述生成测试用例"""
    if not request.description.strip():
        raise HTTPException(status_code=400, detail="描述不能为空")
    
    try:
        response = ai_service.generate_test_cases(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI生成失败: {str(e)}")


@router.post("/analyze-response", summary="分析响应并建议断言")
async def analyze_response(response_data: Dict[str, Any]):
    """分析API响应并建议断言规则"""
    try:
        suggestions = ai_service.analyze_response(response_data)
        return {
            "suggestions": suggestions,
            "count": len(suggestions)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


@router.post("/optimize-test", summary="优化测试用例")
async def optimize_test_case(test_case_data: Dict[str, Any]):
    """分析测试用例并提供优化建议"""
    try:
        # 这里简化处理，实际应该将字典转换为TestCase对象
        suggestions = ai_service.optimize_test_case(None)  # 简化实现
        return {
            "suggestions": suggestions,
            "count": len(suggestions)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"优化分析失败: {str(e)}")


@router.get("/health", summary="AI服务健康检查")
async def ai_health_check():
    """检查AI服务状态"""
    return {
        "status": "healthy" if ai_service.openai_client else "limited",
        "message": "AI服务正常" if ai_service.openai_client else "AI服务受限（未配置OpenAI）",
        "features": {
            "test_generation": True,
            "response_analysis": True,
            "test_optimization": True
        }
    }
