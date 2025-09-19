"""
配置文件示例
"""
import os
from pathlib import Path

# 基础配置
BASE_DIR = Path(__file__).parent
REPORTS_DIR = BASE_DIR / "reports"
DATA_DIR = BASE_DIR / "data"

# 创建必要的目录
REPORTS_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)
(DATA_DIR / "excel").mkdir(exist_ok=True)
(DATA_DIR / "json").mkdir(exist_ok=True)
(DATA_DIR / "csv").mkdir(exist_ok=True)

# 服务配置
class Config:
    """应用配置类"""
    
    # 服务配置
    HOST = "0.0.0.0"
    PORT = 8000
    DEBUG = True
    
    # 测试配置
    DEFAULT_TIMEOUT = 30.0
    MAX_CONCURRENT_TESTS = 10
    
    # AI 配置
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = "gpt-3.5-turbo"
    
    # 报告配置
    REPORT_TEMPLATE_DIR = BASE_DIR / "templates"
    REPORT_OUTPUT_DIR = REPORTS_DIR
    
    # 数据驱动配置
    SUPPORTED_DATA_FORMATS = ["excel", "json", "csv"]
    MAX_DATA_ROWS = 1000
    
    # 日志配置
    LOG_LEVEL = "INFO"
    LOG_FILE = BASE_DIR / "logs" / "app.log"
    
    # 安全配置
    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
    ALLOWED_ORIGINS = ["*"]
    
    @classmethod
    def init_app(cls):
        """初始化应用配置"""
        # 创建日志目录
        cls.LOG_FILE.parent.mkdir(exist_ok=True)
        
        # 创建模板目录
        cls.REPORT_TEMPLATE_DIR.mkdir(exist_ok=True)


# 环境特定配置
class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    LOG_LEVEL = "DEBUG"


class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    LOG_LEVEL = "WARNING"
    MAX_CONCURRENT_TESTS = 50


class TestingConfig(Config):
    """测试环境配置"""
    DEBUG = True
    LOG_LEVEL = "DEBUG"
    DEFAULT_TIMEOUT = 5.0


# 配置字典
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(config_name: str = None):
    """获取配置"""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'default')
    
    return config.get(config_name, config['default'])
