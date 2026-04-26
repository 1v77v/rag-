import html
import json
import uuid

import requests
import streamlit as st

st.set_page_config(page_title="企业知识库智能问答", page_icon="🤖", layout="wide")

st.markdown(
    """
    <style>
    html, body, .stApp, [data-testid="stAppViewContainer"] {background:#0e1117!important;color:#f4f4f5!important;}
    [data-testid="stAppViewContainer"] {background:radial-gradient(circle at top left,rgba(137,180,250,.16),transparent 34rem),radial-gradient(circle at bottom right,rgba(166,227,161,.08),transparent 28rem),#0e1117!important;}
    .main .block-container {max-width:1000px;margin:0 auto;padding:1.35rem 1.5rem 2.2rem;background:rgba(30,30,47,.94);border:1px solid rgba(69,71,90,.7);border-radius:28px;box-shadow:0 24px 80px rgba(0,0,0,.34);}
    h1,h2,h3,h4,h5,h6,p,label,span,div {color:#f4f4f5;}
    [data-testid="stMarkdownContainer"] p,[data-testid="stCaptionContainer"] {color:#a6adc8!important;}
    [data-testid="stSidebar"] {width:320px!important;min-width:320px!important;background:transparent!important;padding:1rem .7rem 1rem 1rem;}
    [data-testid="stSidebar"]>div:first-child {width:320px!important;background:rgba(30,30,47,.62)!important;backdrop-filter:blur(18px) saturate(145%);-webkit-backdrop-filter:blur(18px) saturate(145%);border:1px solid rgba(137,180,250,.2);border-radius:16px;box-shadow:0 18px 55px rgba(0,0,0,.38);margin:.8rem .5rem;padding:1.2rem 1rem;}
    .hero {background:linear-gradient(135deg,rgba(137,180,250,.2),rgba(69,71,90,.36));border:1px solid rgba(137,180,250,.24);border-radius:24px;padding:24px 28px;margin-bottom:20px;box-shadow:0 18px 55px rgba(0,0,0,.28);}
    .hero h1 {margin:0;font-size:clamp(25px,4vw,36px);letter-spacing:-.04em;}
    .hero p {margin:10px 0 0;color:#cdd6f4!important;line-height:1.7;}
    .sub-card {background:#1e1e2f;border:1px dashed #6c7086;border-radius:18px;padding:16px 18px;margin-bottom:14px;color:#cdd6f4;transition:.2s ease;}
    .sub-card:hover,[data-testid="stFileUploader"]:hover {border-style:solid;border-color:#89b4fa;box-shadow:0 0 0 4px rgba(137,180,250,.08);transform:translateY(-1px);}
    [data-testid="stFileUploader"] {background:#1e1e2f;border:1.5px dashed #6c7086;border-radius:18px;padding:18px;margin-bottom:1rem;transition:.2s ease;}
    [data-testid="stFileUploader"] section {background:transparent!important;border:0!important;padding:0!important;}
    [data-testid="stFileUploaderDropzone"] {background:rgba(14,17,23,.42)!important;border:1.5px dashed #6c7086!important;border-radius:16px!important;transition:.2s ease;}
    [data-testid="stFileUploaderDropzone"]:hover {border-style:solid!important;border-color:#89b4fa!important;}
    .stTabs [data-baseweb="tab-list"] {gap:10px;background:#1e1e2f;border:1px solid rgba(69,71,90,.82);border-radius:18px;padding:8px;}
    .stTabs [data-baseweb="tab"] {border-radius:14px;color:#cdd6f4;padding:10px 18px;}
    .stTabs [aria-selected="true"] {background:#313244!important;color:#fff!important;}
    .chat-user-wrap,.chat-ai-wrap {display:flex;width:100%;margin:12px 0;}
    .chat-user-wrap {justify-content:flex-end;}
    .chat-ai-wrap {justify-content:flex-start;}
    .chat-user,.chat-ai {max-width:min(78%,760px);padding:13px 16px;line-height:1.72;word-break:break-word;white-space:pre-wrap;box-shadow:0 10px 28px rgba(0,0,0,.2);}
    .chat-user {background:linear-gradient(135deg,#2a2a2a,#3a3a3a);border:1px solid rgba(255,255,255,.08);border-radius:20px 20px 8px 20px;color:#f5f5f5;}
    .chat-ai {background:#2a2a3a;border:1px solid #45475a;border-radius:20px 20px 20px 8px;color:#f4f4f5;}
    .source-line {display:block;width:100%;margin-top:9px;padding-top:7px;border-top:1px solid rgba(137,180,250,.16);color:#89b4fa!important;font-size:12.5px;line-height:1.5;}
    div[data-testid="stTextInput"] input {background:#1e1e2f!important;color:#f4f4f5!important;border:1px solid #45475a!important;border-radius:999px!important;min-height:48px;padding:0 18px!important;transition:.2s ease;}
    div[data-testid="stTextInput"] input:focus {border-color:#89b4fa!important;box-shadow:0 0 0 4px rgba(137,180,250,.18),0 0 24px rgba(137,180,250,.22)!important;}
    .stButton>button,[data-testid="stFileUploader"] button {border-radius:999px!important;border:1px solid rgba(137,180,250,.35)!important;background:linear-gradient(135deg,#313244,#45475a)!important;color:#f4f4f5!important;font-weight:650!important;min-height:42px;transition:.16s ease;}
    .stButton>button:hover,[data-testid="stFileUploader"] button:hover {transform:translateY(-1px);border-color:#89b4fa!important;box-shadow:0 10px 24px rgba(137,180,250,.14);}
    [data-testid="stMetric"] {background:#1e1e2f;border:1px solid #45475a;border-radius:18px;padding:14px;}
    [data-testid="stExpander"],[data-testid="stDataFrame"],div[data-testid="stCodeBlock"] {border-radius:16px!important;overflow:hidden;}
    ::-webkit-scrollbar {width:7px;height:7px;} ::-webkit-scrollbar-track {background:#0e1117;} ::-webkit-scrollbar-thumb {background:#313244;border-radius:999px;} ::-webkit-scrollbar-thumb:hover {background:#45475a;}
    @media (max-width:900px){.main .block-container{padding:1rem .85rem 1.8rem;max-width:calc(100% - 1rem);border-radius:22px;}[data-testid="stSidebar"],[data-testid="stSidebar"]>div:first-child{width:100%!important;min-width:unset!important}.chat-user,.chat-ai{max-width:92%;}.hero{padding:20px;border-radius:20px;}}
    </style>
    """,
    unsafe_allow_html=True,
)


def source_labels(sources: object) -> list[str]:
    if not isinstance(sources, list):
        return []
    labels: list[str] = []
    seen: set[str] = set()
    for item in sources:
        if isinstance(item, dict):
            src = item.get("source") or item.get("file") or item.get("filename") or item.get("document") or "未知来源"
            page = item.get("page") or item.get("page_number")
            label = f"{src} p.{page}" if page else str(src)
        else:
            label = str(item)
        if label and label not in seen:
            labels.append(label)
            seen.add(label)
    return labels


def ai_bubble(text: str, sources: list[str] | None = None, title: str = "助手") -> str:
    safe_text = html.escape(text).replace("\n", "<br/>")
    source_html = ""
    if sources:
        safe_sources = ", ".join(html.escape(item) for item in sources)
        source_html = f'<span class="source-line">📌 引用来源：{safe_sources}</span>'
    return f'<div class="chat-ai-wrap"><div class="chat-ai"><b>{title}：</b><br/>{safe_text}{source_html}</div></div>'


def user_bubble(text: str) -> str:
    return f'<div class="chat-user-wrap"><div class="chat-user"><b>你：</b> {html.escape(text)}</div></div>'


if "session_id" not in st.session_state:
    st.session_state["session_id"] = str(uuid.uuid4())
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

st.markdown(
    """
    <div class="hero">
      <h1>企业知识库智能问答平台</h1>
      <p>支持多格式文档上传、扫描版 PDF OCR、带引用来源的流式问答。</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("系统设置")
    api_base = st.text_input("后端接口地址", "http://localhost:8000")
    st.caption("建议保持默认地址，除非你修改了后端端口。")
    if st.button("新建会话"):
        st.session_state["session_id"] = str(uuid.uuid4())
        st.session_state["chat_history"] = []
        st.success("已新建会话。")
    st.code(f"会话ID: {st.session_state['session_id'][:8]}...", language=None)

tab_upload, tab_chat = st.tabs(["文档入库", "智能问答"])

with tab_upload:
    st.subheader("上传并构建索引")
    st.markdown('<div class="sub-card">支持 PDF / DOCX / DOC / TXT / MD，扫描版 PDF 会自动尝试 OCR。拖拽文件到下方虚线区域即可上传。</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader("选择文档文件", type=["pdf", "docx", "doc", "txt", "md"], accept_multiple_files=True, label_visibility="collapsed")

    if st.button("开始解析并建立索引", type="primary", use_container_width=True):
        if not uploaded:
            st.warning("请先选择要上传的文档。")
        else:
            files = [("files", (f.name, f.getvalue(), f.type or "application/octet-stream")) for f in uploaded]
            with st.spinner("系统正在解析文档并写入向量库，请稍候..."):
                try:
                    resp = requests.post(f"{api_base}/upload", files=files, timeout=900)
                except Exception as exc:
                    st.error(f"上传请求失败：{exc}")
                    st.stop()

            if not resp.ok:
                try:
                    detail = resp.json().get("detail", resp.text)
                except Exception:
                    detail = resp.text
                st.error(f"建立索引失败：{detail}")
            else:
                data = resp.json()
                chunks = data.get("chunks_ingested", 0)
                docs_loaded = data.get("documents_loaded", 0)
                warning = data.get("warning")
                m1, m2 = st.columns(2)
                m1.metric("写入分块数", chunks)
                m2.metric("解析页/段数", docs_loaded)
                if warning:
                    st.warning(warning)
                else:
                    st.success("索引构建完成，可以开始提问。")
                file_reports = data.get("files", [])
                if file_reports:
                    st.markdown("#### 文件解析详情")
                    st.dataframe(file_reports, use_container_width=True, hide_index=True)

with tab_chat:
    st.subheader("知识问答")
    col1, col2 = st.columns([4, 1.2])
    with col1:
        question = st.text_input("请输入你的问题", placeholder="例如：项目部署步骤有哪些？")
    with col2:
        top_k = st.slider("检索片段", 1, 20, 6)

    ask = st.button("开始提问", use_container_width=True)
    if ask:
        if not question.strip():
            st.warning("请输入问题后再提问。")
        else:
            answer_box = st.empty()
            source_box = st.empty()
            result_text: list[str] = []
            sources: list[str] = []
            payload = {"question": question, "session_id": st.session_state["session_id"], "top_k": top_k}
            with requests.post(f"{api_base}/chat/stream", json=payload, headers={"Accept": "text/event-stream"}, stream=True, timeout=900) as resp:
                if not resp.ok:
                    try:
                        detail = resp.json().get("detail", resp.text)
                    except Exception:
                        detail = resp.text
                    st.error(f"问答失败：{detail}")
                else:
                    event_type = None
                    for raw_line in resp.iter_lines(decode_unicode=True):
                        if raw_line is None:
                            continue
                        line = raw_line.strip()
                        if not line:
                            continue
                        if line.startswith("event:"):
                            event_type = line.split(":", 1)[1].strip()
                            continue
                        if not line.startswith("data:"):
                            continue
                        data = line.split(":", 1)[1].strip()
                        if event_type == "token":
                            result_text.append(json.loads(data).get("text", ""))
                            answer_box.markdown(ai_bubble("".join(result_text), sources, "AI 回复"), unsafe_allow_html=True)
                        elif event_type == "sources":
                            raw_sources = json.loads(data)
                            sources = source_labels(raw_sources)
                            answer_box.markdown(ai_bubble("".join(result_text), sources, "AI 回复"), unsafe_allow_html=True)
                            with source_box.expander("查看引用详情", expanded=False):
                                st.json(raw_sources, expanded=False)

            final_answer = "".join(result_text).strip()
            if final_answer:
                st.session_state["chat_history"].append({"q": question, "a": final_answer, "sources": sources})
                st.success("回答完成。")

    if st.session_state["chat_history"]:
        st.markdown("#### 最近对话")
        for item in reversed(st.session_state["chat_history"][-6:]):
            st.markdown(user_bubble(item["q"]), unsafe_allow_html=True)
            st.markdown(ai_bubble(item["a"], item.get("sources")), unsafe_allow_html=True)
