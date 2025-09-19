"""
数据驱动测试模块
"""
import json
import pandas as pd
from typing import List, Dict, Any, Optional
from pathlib import Path
from models.test_case import TestCase, DataSourceType, DataFile


class DataDriver:
    """数据驱动测试类"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
    
    def load_data(self, data_file: DataFile) -> List[Dict[str, Any]]:
        """加载测试数据"""
        file_path = Path(data_file.file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"数据文件不存在: {file_path}")
        
        if data_file.file_type == DataSourceType.EXCEL:
            return self._load_excel_data(file_path)
        elif data_file.file_type == DataSourceType.JSON:
            return self._load_json_data(file_path)
        elif data_file.file_type == DataSourceType.CSV:
            return self._load_csv_data(file_path)
        else:
            raise ValueError(f"不支持的数据文件类型: {data_file.file_type}")
    
    def _load_excel_data(self, file_path: Path) -> List[Dict[str, Any]]:
        """加载 Excel 数据"""
        try:
            df = pd.read_excel(file_path)
            return df.to_dict('records')
        except Exception as e:
            raise ValueError(f"Excel 文件加载失败: {str(e)}")
    
    def _load_json_data(self, file_path: Path) -> List[Dict[str, Any]]:
        """加载 JSON 数据"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 如果是单个对象，转换为列表
            if isinstance(data, dict):
                return [data]
            elif isinstance(data, list):
                return data
            else:
                raise ValueError("JSON 数据格式不正确")
        except Exception as e:
            raise ValueError(f"JSON 文件加载失败: {str(e)}")
    
    def _load_csv_data(self, file_path: Path) -> List[Dict[str, Any]]:
        """加载 CSV 数据"""
        try:
            df = pd.read_csv(file_path)
            return df.to_dict('records')
        except Exception as e:
            raise ValueError(f"CSV 文件加载失败: {str(e)}")
    
    def generate_test_cases(self, base_test_case: TestCase, data_file: DataFile) -> List[TestCase]:
        """基于数据文件生成测试用例"""
        test_data = self.load_data(data_file)
        test_cases = []
        
        for i, data_row in enumerate(test_data):
            # 创建新的测试用例
            test_case = TestCase(
                name=f"{base_test_case.name}_数据行_{i+1}",
                description=f"{base_test_case.description} - 数据驱动测试第{i+1}行",
                method=base_test_case.method,
                url=base_test_case.url,
                headers=base_test_case.headers.copy() if base_test_case.headers else None,
                params=base_test_case.params.copy() if base_test_case.params else None,
                data=base_test_case.data.copy() if base_test_case.data else None,
                json_data=base_test_case.json_data.copy() if base_test_case.json_data else None,
                assertions=base_test_case.assertions.copy(),
                timeout=base_test_case.timeout,
                data_source=data_file.filename
            )
            
            # 替换测试用例中的变量
            test_case = self._replace_variables(test_case, data_row)
            test_cases.append(test_case)
        
        return test_cases
    
    def _replace_variables(self, test_case: TestCase, data_row: Dict[str, Any]) -> TestCase:
        """替换测试用例中的变量"""
        import re
        
        # 替换 URL 中的变量
        test_case.url = self._replace_string_variables(test_case.url, data_row)
        
        # 替换请求头中的变量
        if test_case.headers:
            for key, value in test_case.headers.items():
                test_case.headers[key] = self._replace_string_variables(str(value), data_row)
        
        # 替换参数中的变量
        if test_case.params:
            for key, value in test_case.params.items():
                test_case.params[key] = self._replace_string_variables(str(value), data_row)
        
        # 替换请求体中的变量
        if test_case.data:
            for key, value in test_case.data.items():
                test_case.data[key] = self._replace_string_variables(str(value), data_row)
        
        if test_case.json_data:
            test_case.json_data = self._replace_dict_variables(test_case.json_data, data_row)
        
        # 替换断言中的变量
        for assertion in test_case.assertions:
            if assertion.expected:
                assertion.expected = self._replace_string_variables(str(assertion.expected), data_row)
            if assertion.path:
                assertion.path = self._replace_string_variables(assertion.path, data_row)
        
        return test_case
    
    def _replace_string_variables(self, text: str, data_row: Dict[str, Any]) -> str:
        """替换字符串中的变量"""
        import re
        
        def replace_func(match):
            var_name = match.group(1)
            return str(data_row.get(var_name, match.group(0)))
        
        # 匹配 ${变量名} 格式的变量
        return re.sub(r'\$\{([^}]+)\}', replace_func, text)
    
    def _replace_dict_variables(self, data: Dict[str, Any], data_row: Dict[str, Any]) -> Dict[str, Any]:
        """递归替换字典中的变量"""
        result = {}
        
        for key, value in data.items():
            if isinstance(value, str):
                result[key] = self._replace_string_variables(value, data_row)
            elif isinstance(value, dict):
                result[key] = self._replace_dict_variables(value, data_row)
            elif isinstance(value, list):
                result[key] = [self._replace_string_variables(str(item), data_row) if isinstance(item, str) else item for item in value]
            else:
                result[key] = value
        
        return result
    
    def validate_data_file(self, file_path: str, file_type: DataSourceType) -> Dict[str, Any]:
        """验证数据文件"""
        try:
            file_path_obj = Path(file_path)
            
            if not file_path_obj.exists():
                return {"valid": False, "error": "文件不存在"}
            
            # 根据文件类型进行验证
            if file_type == DataSourceType.EXCEL:
                df = pd.read_excel(file_path)
            elif file_type == DataSourceType.CSV:
                df = pd.read_csv(file_path)
            elif file_type == DataSourceType.JSON:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    df = pd.DataFrame([data])
                elif isinstance(data, list):
                    df = pd.DataFrame(data)
                else:
                    return {"valid": False, "error": "JSON 数据格式不正确"}
            else:
                return {"valid": False, "error": f"不支持的文件类型: {file_type}"}
            
            return {
                "valid": True,
                "columns": df.columns.tolist(),
                "row_count": len(df),
                "sample_data": df.head(3).to_dict('records') if len(df) > 0 else []
            }
            
        except Exception as e:
            return {"valid": False, "error": str(e)}
