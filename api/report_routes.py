"""
报告管理 API 路由
"""
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
from models.test_case import TestExecution
from services.test_service import TestService

router = APIRouter(prefix="/api/reports", tags=["测试报告"])

# 创建测试服务实例
test_service = TestService()


@router.get("/", summary="获取报告列表")
async def get_reports():
    """获取所有执行记录"""
    executions = test_service.get_all_executions()
    return [
        {
            "execution_id": exec.id,
            "total_tests": exec.total_tests,
            "passed_tests": exec.passed_tests,
            "failed_tests": exec.failed_tests,
            "error_tests": exec.error_tests,
            "start_time": exec.start_time,
            "end_time": exec.end_time,
            "status": exec.status
        }
        for exec in executions
    ]


@router.get("/{execution_id}", summary="获取单个执行结果")
async def get_execution(execution_id: int):
    """获取执行结果详情"""
    execution = test_service.get_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail="执行记录不存在")
    return execution


@router.get("/{execution_id}/summary", summary="获取执行摘要")
async def get_execution_summary(execution_id: int):
    """获取执行摘要"""
    summary = test_service.get_execution_summary(execution_id)
    if not summary:
        raise HTTPException(status_code=404, detail="执行记录不存在")
    return summary


@router.post("/{execution_id}/generate", summary="生成测试报告")
async def generate_report(execution_id: int, title: Optional[str] = None):
    """生成测试报告"""
    report = test_service.generate_report(execution_id, title)
    if not report:
        raise HTTPException(status_code=404, detail="执行记录不存在")
    return report


@router.get("/{execution_id}/download", summary="下载测试报告")
async def download_report(execution_id: int):
    """下载HTML格式的测试报告"""
    execution = test_service.get_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail="执行记录不存在")
    
    # 生成报告
    report = test_service.generate_report(execution_id)
    if not report or not report.get("report_path"):
        raise HTTPException(status_code=500, detail="报告生成失败")
    
    return FileResponse(
        path=report["report_path"],
        filename=f"test_report_{execution_id}.html",
        media_type="text/html"
    )


@router.get("/latest", summary="获取最新报告")
async def get_latest_report():
    """获取最新的执行结果"""
    executions = test_service.get_all_executions()
    if not executions:
        raise HTTPException(status_code=404, detail="没有执行记录")
    
    # 按开始时间排序，获取最新的
    latest_execution = max(executions, key=lambda x: x.start_time or datetime.min)
    return latest_execution
