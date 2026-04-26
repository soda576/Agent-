import time
import uuid

import streamlit as st
from Agent.react_agent import ReactAgent

# ===================== 页面基础配置 =====================
st.set_page_config(page_title="智扫通机器人智能客服", layout="wide")

# ===================== 会话状态初始化 =====================
# conversations: dict，存储所有会话  {conv_id: {"title": str, "messages": list}}
# current_conv_id: 当前激活的会话 ID
# agents: dict，每个会话独立的 Agent 实例 {conv_id: ReactAgent}

if "conversations" not in st.session_state:
    st.session_state["conversations"] = {}

if "current_conv_id" not in st.session_state:
    st.session_state["current_conv_id"] = None

if "agents" not in st.session_state:
    st.session_state["agents"] = {}


def _new_conversation():
    """创建一条新会话，返回其 ID"""
    conv_id = str(uuid.uuid4())
    st.session_state["conversations"][conv_id] = {
        "title": "新对话",
        "messages": [],
    }
    st.session_state["agents"][conv_id] = ReactAgent()
    st.session_state["current_conv_id"] = conv_id
    return conv_id



def _switch_conversation(conv_id):
    """切换到指定会话"""
    st.session_state["current_conv_id"] = conv_id


def _delete_conversation(conv_id):
    """删除指定会话"""
    st.session_state["conversations"].pop(conv_id, None)
    st.session_state["agents"].pop(conv_id, None)
    # 如果删除的是当前会话，自动切换
    if st.session_state["current_conv_id"] == conv_id:
        if st.session_state["conversations"]:
            st.session_state["current_conv_id"] = list(
                st.session_state["conversations"].keys()
            )[-1]
        else:
            st.session_state["current_conv_id"] = None


# 首次启动时自动创建一条空会话
if st.session_state["current_conv_id"] is None:
    _new_conversation()

# ===================== 侧边栏 — 历史会话管理 =====================
with st.sidebar:
    st.header("历史会话")

    # 「新建对话」按钮
    if st.button("➕ 新建对话", use_container_width=True):
        _new_conversation()
        st.rerun()

    st.divider()

    # 按创建顺序倒序展示（最新的在上面）
    conv_ids = list(st.session_state["conversations"].keys())[::-1]

    for conv_id in conv_ids:
        conv = st.session_state["conversations"][conv_id]
        is_active = conv_id == st.session_state["current_conv_id"]
        label = f"{'▶ ' if is_active else ''}{conv['title']}"

        col1, col2 = st.columns([5, 1])
        with col1:
            # 点击会话标题切换到对应会话
            if st.button(label, key=f"switch_{conv_id}", use_container_width=True):
                _switch_conversation(conv_id)
                st.rerun()
        with col2:
            # 删除按钮（至少保留一个会话）
            if len(st.session_state["conversations"]) > 1:
                if st.button("🗑", key=f"del_{conv_id}"):
                    _delete_conversation(conv_id)
                    st.rerun()

# ===================== 主聊天区域 =====================
current_id = st.session_state["current_conv_id"]
current_conv = st.session_state["conversations"][current_id]
current_agent = st.session_state["agents"][current_id]

# 标题
st.title("智扫通机器人智能客服")
st.divider()

# 渲染当前会话的历史消息
for message in current_conv["messages"]:
    st.chat_message(message["role"]).write(message["content"])

# 用户输入提示词（与原逻辑一致）
prompt = st.chat_input()

if prompt:
    # --- 展示用户消息 ---
    st.chat_message("user").write(prompt)
    current_conv["messages"].append({"role": "user", "content": prompt})

    # --- 自动将会话标题设为首条用户消息的前 20 个字符 ---
    if current_conv["title"] == "新对话":
        current_conv["title"] = prompt[:20] + ("..." if len(prompt) > 20 else "")

    # --- Agent 流式生成回复（保留原有调用逻辑） ---
    response_messages = []
    with st.spinner("智能客服思考中..."):
        res_stream = current_agent.execute_stream(prompt)

        def capture(generator, cache_list):
            for chunk in generator:
                cache_list.append(chunk)
                for char in chunk:
                    time.sleep(0.01)
                    yield char

        st.chat_message("assistant").write_stream(
            capture(res_stream, response_messages)
        )
        current_conv["messages"].append(
            {"role": "assistant", "content": response_messages[-1]}
        )
        st.rerun()
