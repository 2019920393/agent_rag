"""
客服售后对话机器人 - Streamlit 主入口

基于 Streamlit 的智能客服对话界面。
"""

import streamlit as st
from pathlib import Path
from typing import List, Dict

from agent.react_agent import get_agent, ReactAgent
from rag.vector_store import VectorStore
from model.factory import get_default_embedding_model
from utils.path_tools import get_data_dir
from utils.logger_handler import get_logger


# get_logger(): 获取 logger 实例
logger = get_logger("app")


# 页面配置
st.set_page_config(
    page_title="智净售后客服",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded"
)

# 自定义样式
st.markdown("""
<style>
    /* 聊天容器样式 */
    .stChatMessage {
        padding: 1rem;
        border-radius: 12px;
        margin-bottom: 0.5rem;
    }
    
    /* 用户消息样式 */
    .stChatMessage[data-testid="user-message"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* 助手消息样式 */
    .stChatMessage[data-testid="assistant-message"] {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    /* 侧边栏标题 */
    .sidebar-title {
        font-size: 1.5rem;
        font-weight: bold;
        color: #1f1f1f;
        margin-bottom: 1rem;
    }
    
    /* 主标题渐变效果 */
    .main-title {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    
    .sub-title {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource(show_spinner="正在加载知识库...")
def init_vector_store():
    """
    初始化向量存储并向量化 data/ 目录下的文档（带缓存）。
    
    Returns:
        VectorStore: 向量存储实例
    """
    try:
        # get_default_embedding_model(): 获取嵌入模型实例
        embedding_model = get_default_embedding_model()
        
        if embedding_model is None:
            logger.warning("嵌入模型未配置，知识库功能将不可用")
            return None
        
        # 创建向量存储实例
        vector_store = VectorStore(embedding_model=embedding_model)
        
        # get_data_dir(): 获取 data 目录路径
        data_dir = get_data_dir()
        
        if data_dir.exists():
            # 扫描 data 目录下的所有文档文件
            # Path.glob(): 使用通配符匹配文件
            doc_files = []
            for ext in ["*.txt", "*.md", "*.pdf"]:
                doc_files.extend(data_dir.glob(ext))
            
            if doc_files:
                logger.info(f"发现 {len(doc_files)} 个文档文件，开始向量化...")
                
                # vectorize_files(): 批量向量化文件（自动 MD5 去重）
                success_count = vector_store.vectorize_files(doc_files)
                
                logger.info(f"知识库初始化完成，成功向量化 {success_count} 个文件")
            else:
                logger.info("data 目录下无文档文件")
        else:
            logger.warning(f"data 目录不存在: {data_dir}")
        
        return vector_store
        
    except Exception as e:
        logger.error(f"知识库初始化失败: {e}")
        return None


def init_session_state():
    """初始化会话状态。"""
    # 初始化聊天历史
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # 初始化 Agent
    if "agent" not in st.session_state:
        st.session_state.agent = None
    
    # 初始化向量存储（启动时自动向量化 data/ 目录）
    if "vector_store" not in st.session_state:
        st.session_state.vector_store = init_vector_store()


def get_or_create_agent() -> ReactAgent:
    """
    获取或创建 Agent 实例。
    
    Returns:
        ReactAgent: Agent 实例
    """
    if st.session_state.agent is None:
        try:
            # get_agent(): 获取全局 Agent 实例
            st.session_state.agent = get_agent()
            logger.info("Agent 初始化成功")
        except Exception as e:
            logger.error(f"Agent 初始化失败: {e}")
            st.error(f"⚠️ Agent 初始化失败: {e}")
            return None
    
    return st.session_state.agent


def render_sidebar():
    """渲染侧边栏。"""
    with st.sidebar:
        st.markdown('<p class="sidebar-title">⚙️ 设置</p>', unsafe_allow_html=True)
        
        # 产品型号选择
        product_model = st.selectbox(
            "产品型号",
            ["全部型号", "Mini-Clean 100 (入门款)", "Max-Pro Ultra 5000 (旗舰款)"],
            index=0
        )
        
        st.divider()
        
        # 清除对话按钮
        if st.button("🗑️ 清除对话", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
        
        st.divider()
        
        # 功能说明
        st.markdown("### 📌 我能帮您")
        st.markdown("""
        - � **故障诊断**: 错误代码解读
        - 📖 **使用指导**: 配网、清洁模式
        - �️ **耗材更换**: 滤网、边刷寿命
        - � **保修咨询**: 保修政策说明
        """)
        
        st.divider()
        
        # 关于信息
        st.markdown("### ℹ️ 关于")
        st.markdown("智净售后客服 v1.0")
        st.markdown("基于 LangChain + RAG")


def render_chat_history():
    """渲染聊天历史记录。"""
    for message in st.session_state.messages:
        role = message["role"]
        content = message["content"]
        
        with st.chat_message(role):
            st.markdown(content)


def handle_user_input(user_input: str):
    """
    处理用户输入。
    
    Args:
        user_input: 用户输入的文本
    """
    # 添加用户消息到历史
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })
    
    # 显示用户消息
    with st.chat_message("user"):
        st.markdown(user_input)
    
    # 获取 Agent
    agent = get_or_create_agent()
    
    if agent is None:
        # Agent 未初始化，返回错误信息
        error_msg = "抱歉，系统暂时无法响应，请稍后再试。"
        st.session_state.messages.append({
            "role": "assistant",
            "content": error_msg
        })
        with st.chat_message("assistant"):
            st.markdown(error_msg)
        return
    
    # 显示助手消息（流式输出）
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            # 使用流式执行
            # agent.execute_stream(): 流式执行 Agent，逐步返回结果
            with st.spinner("思考中..."):
                # 这里使用同步调用，因为流式可能有兼容性问题
                response = agent.invoke(user_input)
                full_response = response
            
            message_placeholder.markdown(full_response)
            
        except Exception as e:
            logger.error(f"Agent 执行出错: {e}")
            full_response = f"抱歉，处理您的请求时出错了：{str(e)}"
            message_placeholder.markdown(full_response)
    
    # 添加助手回复到历史
    st.session_state.messages.append({
        "role": "assistant",
        "content": full_response
    })


def render_welcome_message():
    """渲染欢迎消息。"""
    if not st.session_state.messages:
        st.markdown("""
        <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #e8f4f8 0%, #d4e7ed 100%); border-radius: 16px; margin-bottom: 2rem;">
            <h3>👋 欢迎使用智净售后客服</h3>
            <p style="color: #666;">我是您的专属客服，可以帮您解答扫地机器人的使用问题、故障排查、耗材更换等售后咨询。</p>
            <p style="color: #888; font-size: 0.9rem;">请描述您遇到的问题，我会尽力为您解答。</p>
        </div>
        """, unsafe_allow_html=True)
        
        # 快捷问题按钮
        st.markdown("##### 💡 常见问题：")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("� 机器红灯闪烁怎么办？", use_container_width=True):
                handle_user_input("机器红灯闪烁是什么意思？")
                st.rerun()
            
            if st.button("� 如何给机器配网？", use_container_width=True):
                handle_user_input("如何给扫地机器人配网？")
                st.rerun()
        
        with col2:
            if st.button("🧹 滤网多久更换一次？", use_container_width=True):
                handle_user_input("HEPA滤网多久更换一次？")
                st.rerun()
            
            if st.button("� 电池续航变短了", use_container_width=True):
                handle_user_input("电池续航明显变短怎么办？")
                st.rerun()


def main():
    """主函数。"""
    # 初始化会话状态
    init_session_state()
    
    # 渲染标题
    st.markdown('<p class="main-title">🤖 智净售后客服</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-title">智净系列 AI 扫地机器人 · 7×24小时为您服务</p>', unsafe_allow_html=True)
    
    # 渲染侧边栏
    render_sidebar()
    
    # 渲染欢迎消息或聊天历史
    if not st.session_state.messages:
        render_welcome_message()
    else:
        render_chat_history()
    
    # 用户输入框
    if user_input := st.chat_input("请输入您的问题..."):
        handle_user_input(user_input)


if __name__ == "__main__":
    main()
