import time
import uuid
from datetime import datetime

import streamlit as st
from Agent.react_agent import ReactAgent

# ==================== 页面配置 ====================
st.set_page_config(
    page_title="智扫通机器人智能客服",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== Session State 初始化 ====================
# 初始化 Agent（全局唯一实例）
if "agent" not in st.session_state:
    st.session_state["agent"] = ReactAgent()

# 初始化会话列表（存储所有历史会话）
# 结构: [{"id": "uuid", "title": "会话标题", "messages": [...], "created_at": "时间戳"}]
if "conversations" not in st.session_state:
    st.session_state["conversations"] = []

# 当前活跃会话的 ID
if "current_conversation_id" not in st.session_state:
    st.session_state["current_conversation_id"] = None

# 当前对话消息列表（兼容原有逻辑）
if "message" not in st.session_state:
    st.session_state["message"] = []

# 侧边栏折叠状态
if "sidebar_collapsed" not in st.session_state:
    st.session_state["sidebar_collapsed"] = False


# ==================== 辅助函数 ====================
def create_new_conversation():
    """创建新会话"""
    new_id = str(uuid.uuid4())
    new_conversation = {
        "id": new_id,
        "title": f"新对话 {datetime.now().strftime('%m/%d %H:%M')}",
        "messages": [],
        "created_at": datetime.now().isoformat()
    }
    st.session_state["conversations"].insert(0, new_conversation)  # 新会话插入到最前面
    st.session_state["current_conversation_id"] = new_id
    st.session_state["message"] = []  # 清空当前消息列表
    # 重置 Agent 状态（如果 Agent 有 reset 方法的话）
    # st.session_state["agent"].reset()  # 可根据实际 Agent 实现取消注释
    st.rerun()


def switch_conversation(conv_id):
    """切换到指定会话"""
    st.session_state["current_conversation_id"] = conv_id
    # 找到对应会话并加载消息
    for conv in st.session_state["conversations"]:
        if conv["id"] == conv_id:
            st.session_state["message"] = conv["messages"].copy()
            break
    st.rerun()


def delete_conversation(conv_id):
    """删除指定会话"""
    st.session_state["conversations"] = [
        c for c in st.session_state["conversations"] if c["id"] != conv_id
    ]
    # 如果删除的是当前会话，切换到其他会话或清空
    if st.session_state["current_conversation_id"] == conv_id:
        if st.session_state["conversations"]:
            # 切换到第一个会话
            first_conv = st.session_state["conversations"][0]
            st.session_state["current_conversation_id"] = first_conv["id"]
            st.session_state["message"] = first_conv["messages"].copy()
        else:
            # 没有会话了，清空状态
            st.session_state["current_conversation_id"] = None
            st.session_state["message"] = []
    st.rerun()


def get_current_conversation():
    """获取当前会话对象"""
    current_id = st.session_state["current_conversation_id"]
    if current_id:
        for conv in st.session_state["conversations"]:
            if conv["id"] == current_id:
                return conv
    return None


def update_current_conversation_messages():
    """更新当前会话的消息列表"""
    conv = get_current_conversation()
    if conv:
        conv["messages"] = st.session_state["message"].copy()
        # 如果是第一条用户消息，更新会话标题
        if len(st.session_state["message"]) == 1:
            first_msg = st.session_state["message"][0]["content"]
            # 截取前20个字符作为标题
            conv["title"] = first_msg[:20] + ("..." if len(first_msg) > 20 else "")


def toggle_sidebar():
    """切换侧边栏折叠状态"""
    st.session_state["sidebar_collapsed"] = not st.session_state["sidebar_collapsed"]
    st.rerun()


# ==================== 侧边栏布局 ====================
# 使用 CSS 控制侧边栏宽度
st.markdown("""
<style>
    /* 侧边栏样式优化 */
    [data-testid="stSidebar"] {
        min-width: 280px !important;
        max-width: 320px !important;
    }

    /* 新建对话按钮样式 */
    .new-chat-btn {
        width: 100%;
        padding: 12px 16px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        font-size: 14px;
        font-weight: 500;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    .new-chat-btn:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }

    /* 历史会话项样式 */
    .conversation-item {
        display: flex;
        align-items: center;
        padding: 10px 12px;
        margin: 4px 0;
        border-radius: 8px;
        cursor: pointer;
        transition: background-color 0.2s ease;
    }
    .conversation-item:hover {
        background-color: rgba(255, 255, 255, 0.1);
    }
    .conversation-item.active {
        background-color: rgba(102, 126, 234, 0.3);
        border-left: 3px solid #667eea;
    }

    /* 会话标题文本 */
    .conv-title {
        flex: 1;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        font-size: 14px;
        color: #e0e0e0;
    }

    /* 删除按钮 */
    .delete-btn {
        opacity: 0;
        padding: 4px 8px;
        border-radius: 4px;
        transition: all 0.2s ease;
    }
    .conversation-item:hover .delete-btn {
        opacity: 1;
    }
    .delete-btn:hover {
        background-color: rgba(255, 82, 82, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# 侧边栏内容
with st.sidebar:
    st.markdown("### 💬 智扫通客服")

    # 新建对话按钮
    if st.button("➕ 新建对话", use_container_width=True, type="primary"):
        create_new_conversation()

    st.divider()

    # 历史会话列表标题
    st.markdown("**历史记录**")

    # 会话列表容器
    if st.session_state["conversations"]:
        for i, conv in enumerate(st.session_state["conversations"]):
            # 使用列布局：标题 + 删除按钮
            col_title, col_delete = st.columns([5, 1])

            with col_title:
                # 判断是否为当前活跃会话
                is_active = conv["id"] == st.session_state["current_conversation_id"]

                # 会话按钮
                button_type = "primary" if is_active else "secondary"
                if st.button(
                    f"{'▶ ' if is_active else ''}{conv['title']}",
                    key=f"conv_{conv['id']}",
                    use_container_width=True,
                ):
                    if not is_active:
                        switch_conversation(conv["id"])

            with col_delete:
                # 删除按钮
                if st.button("🗑️", key=f"del_{conv['id']}", help="删除此对话"):
                    delete_conversation(conv["id"])

    else:
        st.info("暂无历史记录\n\n点击上方「新建对话」开始", icon="📭")

    st.divider()

    # 底部信息
    st.caption(f"共 {len(st.session_state['conversations'])} 个对话")

# ==================== 主聊天界面 ====================
# 如果没有会话，显示欢迎页面
if not st.session_state["conversations"] or st.session_state["current_conversation_id"] is None:
    st.markdown("""
    <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; height: 60vh;">
        <h1 style="font-size: 48px; margin-bottom: 20px;">🤖 智扫通机器人智能客服</h1>
        <p style="font-size: 18px; color: #888; margin-bottom: 30px;">您好！我是智能客服助手，有什么可以帮助您的吗？</p>
    </div>
    """, unsafe_allow_html=True)
else:
    # 显示标题
    current_conv = get_current_conversation()
    if current_conv:
        st.title(f"🤖 {current_conv['title']}")

    # 显示历史消息
    for message in st.session_state["message"]:
        with st.chat_message(message["role"]):
            st.write(message["content"])

# ==================== 用户输入处理 ====================
prompt = st.chat_input("请输入您的问题...")

if prompt:
    # 如果没有当前会话，先创建一个
    if st.session_state["current_conversation_id"] is None:
        create_new_conversation()

    # 显示用户消息
    with st.chat_message("user"):
        st.write(prompt)

    # 添加用户消息到列表
    st.session_state["message"].append({"role": "user", "content": prompt})
    update_current_conversation_messages()

    # ==================== Agent 核心调用逻辑（保持原有逻辑不变）====================
    response_messages = []
    with st.spinner("智能客服思考中..."):
        res_stream = st.session_state["agent"].execute_stream(prompt)

        def capture(generator, cache_list):
            """捕获流式响应并缓存"""
            for chunk in generator:
                cache_list.append(chunk)
                for char in chunk:
                    time.sleep(0.01)
                    yield char

        # 流式输出助手回复
        with st.chat_message("assistant"):
            st.write_stream(capture(res_stream, response_messages))

    # 保存助手回复
    st.session_state["message"].append({"role": "assistant", "content": response_messages[-1]})
    update_current_conversation_messages()

    st.rerun()
