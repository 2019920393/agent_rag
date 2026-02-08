"""
Agent 工具列表模块

定义 Agent 可使用的工具函数，用于扩展 Agent 能力。
"""

from datetime import datetime
from typing import Optional

from langchain_core.tools import tool

from utils.logger_handler import get_logger


# get_logger(): 获取 logger 实例，返回 logging.Logger 对象
logger = get_logger("agent_tools")


@tool
def rag_summarize(question: str) -> str:
    """
    基于知识库进行问答总结。
    
    使用 RAG 技术从向量数据库中检索相关文档，并生成回答。
    
    Args:
        question: 用户的问题
        
    Returns:
        str: 基于知识库生成的回答
    """
    try:
        # 延迟导入避免循环引用
        from rag.rag_service import RagSummarizeService
        from rag.vector_store import VectorStore
        from model.factory import get_default_chat_model, get_default_embedding_model
        
        # get_default_embedding_model(): 获取嵌入模型实例
        embedding_model = get_default_embedding_model()
        
        # 创建向量存储实例
        vector_store = VectorStore(embedding_model=embedding_model)
        
        # get_default_chat_model(): 获取聊天模型实例
        llm = get_default_chat_model()
        
        # 创建 RAG 服务
        rag_service = RagSummarizeService(
            vector_store=vector_store,
            model=llm
        )
        
        # rag_service.rag_summarize(): 执行 RAG 问答，返回回答字符串
        result = rag_service.rag_summarize(question)
        
        logger.info(f"RAG 问答工具调用成功: {question[:30]}...")
        return result
        
    except Exception as e:
        logger.error(f"RAG 问答工具调用失败: {e}")
        return f"抱歉，无法回答该问题: {str(e)}"


@tool
def get_weather(city: str) -> str:
    """
    获取指定城市的天气信息。
    
    Args:
        city: 城市名称，如 "北京"、"上海"
        
    Returns:
        str: 天气信息描述
    """
    # TODO: 接入真实天气 API
    # 目前返回模拟数据
    logger.info(f"获取天气信息: {city}")
    
    # 模拟天气数据
    mock_weather = {
        "北京": "晴，温度 15°C，湿度 45%",
        "上海": "多云，温度 18°C，湿度 60%",
        "广州": "小雨，温度 22°C，湿度 80%",
        "深圳": "阴，温度 20°C，湿度 70%",
    }
    
    weather = mock_weather.get(city, f"{city} 天气：晴，温度 16°C")
    return f"{city} 当前天气：{weather}"


@tool
def get_user_location() -> str:
    """
    获取用户当前位置信息。
    
    Returns:
        str: 用户位置信息
    """
    # TODO: 接入真实定位服务
    # 目前返回模拟数据
    logger.info("获取用户位置信息")
    
    return "中国 北京市 海淀区"


@tool
def get_user_id() -> str:
    """
    获取当前用户的唯一标识。
    
    Returns:
        str: 用户 ID
    """
    # TODO: 从会话或认证系统获取真实用户 ID
    logger.info("获取用户 ID")
    
    return "user_001"


@tool
def get_current_month() -> str:
    """
    获取当前月份信息。
    
    Returns:
        str: 当前年月，格式如 "2026年2月"
    """
    # datetime.now(): 获取当前时间，返回 datetime 对象
    now = datetime.now()
    
    # strftime(): 格式化日期时间为字符串
    month_str = now.strftime("%Y年%m月")
    
    logger.info(f"获取当前月份: {month_str}")
    return month_str


@tool
def generate_external_data(data_type: str) -> str:
    """
    生成外部数据或调用外部服务。
    
    Args:
        data_type: 数据类型，如 "report"（报告）、"chart"（图表）、"statistics"（统计）
        
    Returns:
        str: 生成的数据或结果描述
    """
    logger.info(f"生成外部数据: {data_type}")
    
    # TODO: 接入真实外部服务
    # 目前返回模拟数据
    mock_data = {
        "report": "已生成月度销售报告，总销售额 100 万元，环比增长 15%。",
        "chart": "已生成销售趋势图表，显示近 6 个月数据。",
        "statistics": "统计数据：用户数 10000，活跃用户 3500，转化率 8.5%。",
    }
    
    result = mock_data.get(data_type, f"已生成 {data_type} 类型的数据。")
    return result


def get_all_tools() -> list:
    """
    获取所有可用的工具列表。
    
    Returns:
        list: 工具函数列表
    """
    tools = [
        rag_summarize,
        get_weather,
        get_user_location,
        get_user_id,
        get_current_month,
        generate_external_data,
    ]
    
    logger.debug(f"获取工具列表，共 {len(tools)} 个工具")
    return tools
