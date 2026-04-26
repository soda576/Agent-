import time
import uuid
from datetime import datetime

import streamlit as st
from Agent.react_agent import ReactAgent

# ==================== 页面配置（必须是第一个 Streamlit 命令）====================
st.set_page_config(
    page_title="智扫通机器人智能客服",
    page_icon="🤖",
    layout="wide",
)

# ==================== 初始化 Session State ====================

# Agent 实例（全局共享——ReactAgent.execute_stream 每次调用构建全新 input_dict，无内部状态）
if "agent" not in st.session_state:
    st.session_state["agent"] = ReactAgent()

# ---- 会话历史仓库 ----
# 结构：{conversation_id: {"title": str, "messages": list, "created_at": str}}
if "conversations" not in st.session_state:
    st.session_state["conversations"] = {}

# 当前激活的会话 ID
if "current_conversation_id" not in st.session_state:
    _init_id = str(uuid.uuid4())
    st.session_state["current_conversation_id"] = _init_id
    st.session_state["conversations"][_init_id] = {
        "title": "新对话",
        "messages": [],
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }

# 当前会话消息列表（主聊天区域直接引用此变量渲染）
if "message" not in st.session_state:
    st.session_state["message"] = []


# ==================== 会话管理辅助函数 ====================


def save_current_messages():
    """将当前 message 列表持久化到 conversations 字典对应条目中"""
    cid = st.session_state["current_conversation_id"]
    conv = st.session_state["conversations"].get(cid)
    if conv is not None:
        conv["messages"] = list(st.session_state["message"])


def switch_conversation(target_id):
    """切换会话：保存当前 → 替换 ID → 加载目标消息"""
    save_current_messages()
    st.session_state["current_conversation_id"] = target_id
    st.session_state["message"] = list(
        st.session_state["conversations"][target_id]["messages"]
    )


def create_new_conversation():
    """新建会话：保存当前 → 创建空白会话并切换"""
    save_current_messages()
    new_id = str(uuid.uuid4())
    st.session_state["conversations"][new_id] = {
        "title": "新对话",
        "messages": [],
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    st.session_state["current_conversation_id"] = new_id
    st.session_state["message"] = []


def delete_conversation(conv_id):
    """删除指定会话，若删除的是当前会话则自动切换"""
    del st.session_state["conversations"][conv_id]
    is_current = conv_id == st.session_state["current_conversation_id"]
    if is_current:
        if st.session_state["conversations"]:
            # 切换到剩余最新会话
            remaining = sorted(
                st.session_state["conversations"].items(),
                key=lambda x: x[1]["created_at"],
                reverse=True,
            )
            switch_conversation(remaining[0][0])
        else:
            # 全部删光，自动新建
            create_new_conversation()


# ==================== 侧边栏：历史会话管理 ====================
with st.sidebar:
    st.title("💬 智扫通客服")

    # —— 新建对话按钮 ——
    if st.button("➕ 新建对话", use_container_width=True, type="primary"):
        create_new_conversation()
        st.rerun()

    st.divider()
    st.subheader("历史会话")

    # 按创建时间倒序排列（最新在上）
    sorted_convs = sorted(
        st.session_state["conversations"].items(),
        key=lambda x: x[1]["created_at"],
        reverse=True,
    )

    for conv_id, conv_data in sorted_convs:
        is_active = conv_id == st.session_state["current_conversation_id"]

        # 行布局：左侧会话标题按钮 + 右侧删除按钮
        col_title, col_del = st.columns([5, 1])

        with col_title:
            # 激活会话加 ▸ 前缀并使用 primary 样式高亮
            label = f"▸ {conv_data['title']}" if is_active else conv_data["title"]
            btn_type = "primary" if is_active else "secondary"
            if st.button(
                label,
                key=f"conv_{conv_id}",
                use_container_width=True,
                type=btn_type,
            ):
                if not is_active:
                    switch_conversation(conv_id)
                    st.rerun()

        with col_del:
            if st.button("🗑", key=f"del_{conv_id}", help="删除此会话"):
                delete_conversation(conv_id)
                st.rerun()

    # 侧边栏底部信息
    st.divider()
    st.caption(f"共 {len(st.session_state['conversations'])} 个会话")


# ==================== 主聊天区域 ====================
st.title("智扫通机器人智能客服")
st.divider()

# 渲染当前会话的消息历史
for message in st.session_state["message"]:
    st.chat_message(message["role"]).write(message["content"])

# 用户输入提示词
prompt = st.chat_input()

if prompt:
    st.chat_message("user").write(prompt)
    st.session_state["message"].append({"role": "user", "content": prompt})

    # —— 自动更新会话标题：取首条用户消息前 20 字符 ——
    cid = st.session_state["current_conversation_id"]
    conv = st.session_state["conversations"].get(cid)
    if conv and conv["title"] == "新对话":
        conv["title"] = prompt[:20] + ("..." if len(prompt) > 20 else "")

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
        st.session_state["message"].append(
            {"role": "assistant", "content": response_messages[-1]}
        )

        # 持久化最新消息到会话字典
        save_current_messages()
        st.rerun()
