"""
测试用例 API 路由
"""
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from models.test_case import TestCase, TestExecution, TestResult
from services.test_service import TestService

router = APIRouter(prefix="/api/tests", tags=["测试用例管理"])

# 创建测试服务实例
test_service = TestService()


@router.post("/", response_model=TestCase, summary="创建测试用例")
async def create_test_case(test_case: TestCase):
    """创建新的测试用例"""
    try:
        created_test = test_service.create_test_case(test_case)
        return created_test
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"创建测试用例失败: {str(e)}")


@router.get("/", response_model=List[TestCase], summary="获取所有测试用例")
async def get_all_test_cases():
    """获取所有测试用例列表"""
    return test_service.get_all_test_cases()


@router.get("/{test_id}", response_model=TestCase, summary="获取单个测试用例")
async def get_test_case(test_id: int):
    """根据ID获取测试用例"""
    test_case = test_service.get_test_case(test_id)
    if not test_case:
        raise HTTPException(status_code=404, detail="测试用例不存在")
    return test_case


@router.put("/{test_id}", response_model=TestCase, summary="更新测试用例")
async def update_test_case(test_id: int, test_case: TestCase):
    """更新测试用例"""
    updated_test = test_service.update_test_case(test_id, test_case)
    if not updated_test:
        raise HTTPException(status_code=404, detail="测试用例不存在")
    return updated_test


@router.delete("/{test_id}", summary="删除测试用例")
async def delete_test_case(test_id: int):
    """删除测试用例"""
    success = test_service.delete_test_case(test_id)
    if not success:
        raise HTTPException(status_code=404, detail="测试用例不存在")
    return {"message": "测试用例删除成功"}


@router.post("/execute", response_model=TestExecution, summary="执行测试用例")
async def execute_tests(test_ids: List[int]):
    """执行指定的测试用例"""
    if not test_ids:
        raise HTTPException(status_code=400, detail="请提供要执行的测试用例ID")
    
    execution = test_service.execute_tests(test_ids)
    return execution


@router.get("/{test_id}/execute", response_model=TestResult, summary="执行单个测试用例")
async def execute_single_test(test_id: int):
    """执行单个测试用例"""
    result = test_service.execute_test(test_id)
    if not result:
        raise HTTPException(status_code=404, detail="测试用例不存在")
    return result


@router.get("/search", response_model=List[TestCase], summary="搜索测试用例")
async def search_test_cases(keyword: str = Query(..., description="搜索关键词")):
    """根据关键词搜索测试用例"""
    if not keyword.strip():
        raise HTTPException(status_code=400, detail="搜索关键词不能为空")
    
    results = test_service.search_test_cases(keyword)
    return results


@router.get("/statistics", summary="获取测试统计信息")
async def get_test_statistics():
    """获取测试统计信息"""
    return test_service.get_test_statistics()
