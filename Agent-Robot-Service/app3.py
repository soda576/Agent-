import time
import uuid

import streamlit as st
from Agent.react_agent import ReactAgent

# ==================== 核心状态初始化（新增） ====================
# 初始化会话历史管理状态
if "chat_sessions" not in st.session_state:
    # 存储所有会话: {session_id: {name: 会话名称, messages: 消息列表}}
    st.session_state["chat_sessions"] = {}

if "current_session_id" not in st.session_state:
    st.session_state["current_session_id"] = None

if "sidebar_collapsed" not in st.session_state:
    st.session_state["sidebar_collapsed"] = False

# 原有 Agent 和消息状态初始化（兼容原有逻辑）
if "agent" not in st.session_state:
    st.session_state["agent"] = ReactAgent()

# ==================== 会话管理函数（新增） ====================
def create_new_chat():
    """创建新对话"""
    session_id = str(uuid.uuid4())[:8]  # 生成简短的唯一ID
    # 使用默认名称，第一条消息后会自动更新
    st.session_state["chat_sessions"][session_id] = {
        "name": f"新对话 {len(st.session_state['chat_sessions']) + 1}",
        "messages": []
    }
    st.session_state["current_session_id"] = session_id
    st.rerun()

def switch_chat(session_id):
    """切换到指定会话"""
    st.session_state["current_session_id"] = session_id
    st.rerun()

def get_current_messages():
    """获取当前会话的消息列表"""
    if st.session_state["current_session_id"]:
        return st.session_state["chat_sessions"][st.session_state["current_session_id"]]["messages"]
    return []

def update_session_name(session_id, first_message):
    """根据第一条消息更新会话名称"""
    if session_id in st.session_state["chat_sessions"]:
        # 截取前20个字符作为会话名称
        session_name = first_message[:20] + "..." if len(first_message) > 20 else first_message
        st.session_state["chat_sessions"][session_id]["name"] = session_name

# ==================== 侧边栏布局（新增） ====================
# 侧边栏折叠切换按钮（悬浮在左上角）
col_sidebar_toggle, col_title = st.columns([1, 20])
with col_sidebar_toggle:
    if st.button("☰", help="展开/收起侧边栏"):
        st.session_state["sidebar_collapsed"] = not st.session_state["sidebar_collapsed"]
        st.rerun()

with col_title:
    st.title("智扫通机器人智能客服")

st.divider()

# 渲染侧边栏
if not st.session_state["sidebar_collapsed"]:
    with st.sidebar:
        st.markdown("### 💬 对话")

        # 新建对话按钮
        if st.button("➕ 新建对话", use_container_width=True, type="primary"):
            create_new_chat()

        st.divider()

        # 历史会话列表
        st.markdown("#### 历史对话")
        if st.session_state["chat_sessions"]:
            # 按创建顺序倒序显示（最新的在最上面）
            for session_id in reversed(list(st.session_state["chat_sessions"].keys())):
                session = st.session_state["chat_sessions"][session_id]
                # 高亮当前会话
                is_active = session_id == st.session_state["current_session_id"]
                button_type = "primary" if is_active else "secondary"

                if st.button(
                    f"📝 {session['name']}",
                    key=f"session_{session_id}",
                    use_container_width=True,
                    type=button_type
                ):
                    switch_chat(session_id)
        else:
            st.info("暂无历史对话，开始您的第一个对话吧！")

# ==================== 主聊天区域（改造原有逻辑） ====================
# 确保当前有活动会话（懒初始化）
if not st.session_state["current_session_id"] and st.session_state["chat_sessions"]:
    # 如果有历史会话，默认选中第一个
    st.session_state["current_session_id"] = list(st.session_state["chat_sessions"].keys())[-1]

# 获取当前会话消息（兼容原有变量名，减少侵入）
current_messages = get_current_messages()

# 渲染消息（原有逻辑改造，使用当前会话消息）
for message in current_messages:
    st.chat_message(message["role"]).write(message["content"])

# 用户输入提示词
prompt = st.chat_input()

if prompt:
    # 如果还没有会话，自动创建第一个会话
    if not st.session_state["current_session_id"]:
        create_new_chat()  # 这会触发 rerun

    # 重新获取当前会话ID（确保上面创建后获取到）
    current_session_id = st.session_state["current_session_id"]
    messages = st.session_state["chat_sessions"][current_session_id]["messages"]

    # 显示用户消息
    st.chat_message("user").write(prompt)
    messages.append({"role": "user", "content": prompt})

    # 如果是第一条消息，更新会话名称
    if len(messages) == 1:
        update_session_name(current_session_id, prompt)

    # 原有 Agent 调用逻辑（保持不变）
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
        messages.append({"role": "assistant", "content": response_messages[-1]})
        st.rerun()
