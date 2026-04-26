import time
import uuid

import streamlit as st
from Agent.react_agent import ReactAgent

# ========== 新增：历史会话管理工具函数 ==========
def get_session_title(messages):
    """从消息列表中提取会话标题（取第一条用户消息或默认标题）"""
    for msg in messages:
        if msg["role"] == "user":
            # 标题最多显示20个字符
            title = msg["content"][:20]
            if len(msg["content"]) > 20:
                title += "..."
            return title
    return "新对话"


def create_new_session():
    """创建新会话"""
    new_session_id = str(uuid.uuid4())
    # 保存当前会话（如果有消息）
    current_messages = st.session_state.get("message", [])
    if current_messages:
        current_id = st.session_state.get("current_session_id")
        if current_id:
            st.session_state["sessions"][current_id] = {
                "title": get_session_title(current_messages),
                "messages": current_messages.copy()
            }
    # 初始化新会话
    st.session_state["current_session_id"] = new_session_id
    st.session_state["message"] = []
    # 新会话暂不存入sessions，直到有消息
    st.rerun()


def load_session(session_id):
    """加载指定会话"""
    # 先保存当前会话（如果有消息且不是新建的空会话）
    current_messages = st.session_state.get("message", [])
    current_id = st.session_state.get("current_session_id")
    if current_messages and current_id:
        st.session_state["sessions"][current_id] = {
            "title": get_session_title(current_messages),
            "messages": current_messages.copy()
        }
    # 加载目标会话
    if session_id in st.session_state["sessions"]:
        target_session = st.session_state["sessions"][session_id]
        st.session_state["current_session_id"] = session_id
        st.session_state["message"] = target_session["messages"].copy()
    st.rerun()

# ========== 初始化 Session State ==========
# 原有的agent初始化
if "agent" not in st.session_state:
    st.session_state["agent"] = ReactAgent()

# 新增：历史会话存储
if "sessions" not in st.session_state:
    st.session_state["sessions"] = {}  # 格式: {session_id: {"title": "...", "messages": [...]}}

# 新增：当前会话ID
if "current_session_id" not in st.session_state:
    st.session_state["current_session_id"] = str(uuid.uuid4())

# 原有的message初始化保持不变
if "message" not in st.session_state:
    st.session_state["message"] = []

# ========== 侧边栏布局 (参考 ChatGPT 风格) ==========
with st.sidebar:
    st.markdown("### 对话")

    # 新建对话按钮
    if st.button("+ 新建对话", use_container_width=True, type="primary"):
        create_new_session()

    st.divider()

    st.markdown("##### 历史对话")

    # 先保存当前会话到临时显示列表（用于显示）
    display_sessions = []

    # 添加当前会话到显示列表（如果有消息）
    current_messages = st.session_state.get("message", [])
    current_id = st.session_state.get("current_session_id")

    if current_messages:
        display_sessions.append({
            "id": current_id,
            "title": get_session_title(current_messages),
            "is_current": True
        })

    # 添加历史会话（排除当前会话）
    for sess_id, sess_data in st.session_state["sessions"].items():
        if sess_id != current_id:
            display_sessions.append({
                "id": sess_id,
                "title": sess_data["title"],
                "is_current": False
            })

    # 按时间倒序显示（UUID有一定顺序，但简化处理）
    if not display_sessions:
        st.info("暂无历史对话")
    else:
        for sess in display_sessions:
            # 高亮显示当前会话
            button_type = "primary" if sess["is_current"] else "secondary"
            # 使用st.button的use_container_width让按钮占满宽度
            if st.button(
                sess["title"],
                key=f"btn_{sess['id']}",
                use_container_width=True,
                type=button_type
            ):
                if not sess["is_current"]:
                    load_session(sess["id"])

# ========== 主聊天界面 ==========
st.title("智扫通机器人智能客服")
st.divider()

# 渲染消息（原有逻辑保持不变）
for message in st.session_state["message"]:
    st.chat_message(message["role"]).write(message["content"])

# 用户输入提示词
prompt = st.chat_input()

if prompt:
    st.chat_message("user").write(prompt)
    st.session_state["message"].append({"role": "user", "content": prompt})

    response_messages = []
    with st.spinner("智能客服思考中..."):
        res_stream = st.session_state["agent"].execute_stream(prompt)

        def capture(generator, cache_list):

            for chunk in generator:
                cache_list.append(chunk)

                for char in chunk:
                    time.sleep(0.01)
                    yield char

        st.chat_message("assistant").write_stream(capture(res_stream, response_messages))
        st.session_state["message"].append({"role": "assistant", "content": response_messages[-1]})
        st.rerun()
