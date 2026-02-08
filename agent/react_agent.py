"""
ReAct Agent 模块

基于 LangChain 实现简化版 ReAct Agent。
"""

from typing import Optional, List, Generator

from langchain.agents import AgentExecutor, create_react_agent
from langchain.prompts import PromptTemplate

from model.factory import get_default_chat_model
from agent.tools.agent_tools import get_all_tools
from utils.prompt_loader import load_prompt
from utils.logger_handler import get_logger


# get_logger(): 获取 logger 实例，返回 logging.Logger 对象
logger = get_logger("react_agent")


class ReactAgent:
    """
    ReAct Agent 类
    
    基于 LangChain 的 AgentExecutor 创建智能 Agent，
    支持工具调用和流式输出。
    """
    
    def __init__(
        self,
        model = None,
        tools: Optional[List] = None,
        prompt_name: str = "react_agent"
    ):
        """
        初始化 ReAct Agent。
        
        Args:
            model: LLM 模型实例，默认使用工厂创建
            tools: 工具列表，默认使用 get_all_tools()
            prompt_name: 提示词名称
        """
        # LLM 模型实例
        self.model = model or get_default_chat_model()
        
        # 工具列表
        # get_all_tools(): 获取所有可用工具，返回工具列表
        self.tools: List = tools or get_all_tools()
        
        # 提示词名称
        self._prompt_name: str = prompt_name
        
        # Agent 执行器
        self.agent_executor = None
        
        # 初始化 Agent
        self._create_agent()
    
    def _create_agent(self) -> None:
        """创建 ReAct Agent 实例。"""
        if self.model is None:
            logger.error("LLM 模型未设置，无法创建 Agent")
            return
        
        try:
            # 加载提示词
            prompt_text = load_prompt(self._prompt_name)
            
            # 创建 PromptTemplate
            prompt = PromptTemplate.from_template(prompt_text)
            
            # create_react_agent(): 创建 ReAct Agent
            agent = create_react_agent(
                llm=self.model,
                tools=self.tools,
                prompt=prompt
            )
            
            # AgentExecutor(): 创建 Agent 执行器
            self.agent_executor = AgentExecutor(
                agent=agent,
                tools=self.tools,
                verbose=True,
                handle_parsing_errors=True,
                max_iterations=10
            )
            
            logger.info(f"ReAct Agent 创建成功，工具数量: {len(self.tools)}")
            
        except Exception as e:
            logger.error(f"创建 ReAct Agent 失败: {e}")
            self.agent_executor = None
    
    def invoke(self, input_text: str) -> str:
        """
        同步执行 Agent。
        
        Args:
            input_text: 用户输入文本
            
        Returns:
            str: Agent 的回答
        """
        if self.agent_executor is None:
            logger.error("Agent 未初始化")
            return "错误：Agent 未正确初始化"
        
        try:
            logger.info(f"🚀 Agent 开始执行: {input_text[:50]}...")
            
            # agent_executor.invoke(): 执行 Agent
            result = self.agent_executor.invoke({"input": input_text})
            
            answer = result.get("output", "无法获取回答")
            
            logger.info(f"✅ Agent 执行完成")
            return answer
            
        except Exception as e:
            logger.error(f"Agent 执行失败: {e}")
            return f"执行出错: {str(e)}"
    
    def execute_stream(self, input_text: str) -> Generator[str, None, None]:
        """
        流式执行 Agent（简化版：直接返回完整结果）。
        
        Args:
            input_text: 用户输入文本
            
        Yields:
            str: 输出文本
        """
        result = self.invoke(input_text)
        yield result


# 全局 Agent 实例
_agent_instance: Optional[ReactAgent] = None


def get_agent() -> ReactAgent:
    """
    获取全局 Agent 实例（单例模式）。
    
    Returns:
        ReactAgent: Agent 实例
    """
    global _agent_instance
    
    if _agent_instance is None:
        _agent_instance = ReactAgent()
    
    return _agent_instance
