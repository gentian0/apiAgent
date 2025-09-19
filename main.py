"""
FastAPI 应用主入口
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import uvicorn
from pathlib import Path

# 导入路由
from api.test_routes import router as test_router
from api.report_routes import router as report_router
from api.ai_routes import router as ai_router

# 创建FastAPI应用
app = FastAPI(
    title="AI Agent 接口测试框架",
    description="基于AI Agent的智能接口测试框架，支持自然语言生成测试用例、数据驱动测试和自动化测试报告生成",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(test_router)
app.include_router(report_router)
app.include_router(ai_router)

# 创建必要的目录
Path("reports").mkdir(exist_ok=True)
Path("data").mkdir(exist_ok=True)
Path("data/excel").mkdir(exist_ok=True)
Path("data/json").mkdir(exist_ok=True)
Path("data/csv").mkdir(exist_ok=True)


@app.get("/", response_class=HTMLResponse, summary="首页")
async def root():
    """返回框架首页"""
    html_content = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>AI Agent 接口测试框架</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                margin: 0;
                padding: 0;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
            }
            .container {
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.1);
                padding: 60px;
                text-align: center;
                max-width: 800px;
                margin: 20px;
            }
            h1 {
                color: #333;
                font-size: 3em;
                margin-bottom: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
            }
            .subtitle {
                color: #666;
                font-size: 1.2em;
                margin-bottom: 40px;
            }
            .features {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 30px;
                margin: 40px 0;
            }
            .feature {
                padding: 30px;
                border-radius: 15px;
                background: #f8f9fa;
                transition: transform 0.3s ease;
            }
            .feature:hover {
                transform: translateY(-5px);
                box-shadow: 0 10px 25px rgba(0,0,0,0.1);
            }
            .feature h3 {
                color: #333;
                margin-bottom: 15px;
            }
            .feature p {
                color: #666;
                line-height: 1.6;
            }
            .links {
                margin-top: 40px;
            }
            .link-button {
                display: inline-block;
                padding: 15px 30px;
                margin: 10px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                text-decoration: none;
                border-radius: 25px;
                transition: transform 0.3s ease;
                font-weight: bold;
            }
            .link-button:hover {
                transform: scale(1.05);
            }
            .emoji {
                font-size: 2em;
                margin-bottom: 15px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>AI Agent 接口测试框架</h1>
            <p class="subtitle">智能、高效、易用的接口测试解决方案</p>
            
            <div class="features">
                <div class="feature">
                    <div class="emoji">🤖</div>
                    <h3>AI 智能生成</h3>
                    <p>通过自然语言描述自动生成测试用例，支持智能断言建议和测试优化</p>
                </div>
                <div class="feature">
                    <div class="emoji">📊</div>
                    <h3>数据驱动测试</h3>
                    <p>支持 Excel、JSON、CSV 等多种数据源，实现批量测试和参数化测试</p>
                </div>
                <div class="feature">
                    <div class="emoji">🔍</div>
                    <h3>全面断言支持</h3>
                    <p>支持状态码、响应时间、JSON路径、正则表达式等多种断言类型</p>
                </div>
                <div class="feature">
                    <div class="emoji">📈</div>
                    <h3>详细测试报告</h3>
                    <p>生成美观的HTML测试报告，支持JSON数据导出和统计分析</p>
                </div>
            </div>
            
            <div class="links">
                <a href="/docs" class="link-button">📚 API 文档</a>
                <a href="/redoc" class="link-button">📖 ReDoc 文档</a>
                <a href="/api/tests/statistics" class="link-button">📊 测试统计</a>
            </div>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.get("/health", summary="健康检查")
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "message": "AI Agent 接口测试框架运行正常",
        "version": "1.0.0",
        "features": {
            "test_management": True,
            "ai_generation": True,
            "data_driven": True,
            "reporting": True
        }
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
