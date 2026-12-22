
import streamlit as st
import base64
from pathlib import Path
st.set_page_config(
    page_title="內控實驗室｜公司的守門人",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================
# 學習進度與歷程保存（本機 JSON）
# ==========================
import json
from datetime import datetime
from uuid import uuid4

DATA_FILE = Path(__file__).parent / "learning_data.json"

CHAPTER_STATE_KEYS = {
    1: ["case_submitted", "case_answer", "case_solution",
        "po001_evidence1", "po001_evidence2", "po001_evidence3",
        "total_score", "evidence_score", "answer_score", "solution_score"],
    2: ["payment_submitted", "payment_answer", "payment_solution",
        "payment_review1", "payment_review2", "payment_review3"],
    3: ["ctrl3_submitted", "ctrl3_answer", "ctrl3_solution",
        "ctrl3_evidence1", "ctrl3_evidence2", "ctrl3_evidence3"],
    4: ["ex4_submitted", "ex4_answer", "ex4_solution",
        "ex4_evidence1", "ex4_evidence2", "ex4_evidence3"],
    5: ["ch5_submitted", "ch5_answer", "ch5_solution",
        "ch5_evidence1", "ch5_evidence2", "ch5_evidence3"],
    6: ["ch6_submitted", "ch6_answer", "ch6_solution",
        "ch6_evidence1", "ch6_evidence2", "ch6_evidence3"],
}

CHAPTER_TITLES = {
    1: "文件核對", 2: "付款確認", 3: "授權與分工",
    4: "例外與補件", 5: "跨筆交易", 6: "綜合案件"
}

def load_learning_data():
    if not DATA_FILE.exists():
        return {"version": 1, "latest": {}, "history": []}
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, dict):
            raise ValueError("資料格式不正確")
        data.setdefault("version", 1)
        data.setdefault("latest", {})
        data.setdefault("history", [])
        return data
    except (OSError, json.JSONDecodeError, ValueError):
        # 保留損壞檔案，不自動覆蓋；改以空資料啟動並提示使用者。
        st.session_state["learning_data_warning"] = True
        return {"version": 1, "latest": {}, "history": []}

def save_learning_data(data):
    temp_file = DATA_FILE.with_name(DATA_FILE.name + ".tmp")
    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
    temp_file.replace(DATA_FILE)

def record_chapter_result(chapter_no, score):
    """每個挑戰只新增一次；重新挑戰會產生新的 attempt_id。"""
    data = st.session_state.learning_data
    attempt_key = f"chapter_attempt_id_{chapter_no}"
    if not st.session_state.get(attempt_key):
        st.session_state[attempt_key] = str(uuid4())
    attempt_id = st.session_state[attempt_key]

    if any(item.get("attempt_id") == attempt_id for item in data["history"]):
        return

    snapshot = {
        key: st.session_state.get(key)
        for key in CHAPTER_STATE_KEYS[chapter_no]
    }
    record = {
        "attempt_id": attempt_id,
        "chapter": chapter_no,
        "chapter_title": CHAPTER_TITLES[chapter_no],
        "score": int(score),
        "completed_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "state": snapshot,
    }
    data["history"].append(record)
    data["latest"][str(chapter_no)] = record
    data["version"] = 1
    save_learning_data(data)

def restore_learning_progress():
    """將各章最新已提交結果還原至 session_state，供重新開啟後接續查看。"""
    data = st.session_state.learning_data
    st.session_state.setdefault("chapter_scores", {})
    for chapter_no in range(1, 7):
        record = data.get("latest", {}).get(str(chapter_no))
        if not isinstance(record, dict):
            continue
        state = record.get("state", {})
        for key, value in state.items():
            st.session_state[key] = value
        st.session_state[f"chapter_attempt_id_{chapter_no}"] = record.get("attempt_id")
        st.session_state.chapter_scores[chapter_no] = record.get("score", 0)

st.session_state.learning_data = load_learning_data()
# 每個瀏覽器工作階段只還原一次，避免使用者重新挑戰時，
# 每次 Streamlit rerun 又把舊答案覆蓋回來。
if not st.session_state.get("_learning_progress_restored", False):
    restore_learning_progress()
    st.session_state["_learning_progress_restored"] = True
if st.session_state.get("learning_data_warning"):
    st.warning("學習紀錄檔讀取失敗，已暫以空白紀錄啟動。原 learning_data.json 未被覆蓋，請先備份並檢查該檔案。")

# 讀取辦公室背景圖片
bg_path = (
    Path(__file__).parent
    / "assets"
    / "images"
    / "office_bg.png"
) 
bg_base64 = base64.b64encode(
    bg_path.read_bytes()
).decode("utf-8")

# ==========================
# 1. 遊戲視覺設計
# ==========================

st.markdown("""
<style>

/* 整體背景 */
.stApp {
    background:
        radial-gradient(ellipse at top, #FFF8E9 0%, #EAD9BD 100%);
    color: #344B38;
}

/* 頁面寬度 */
.block-container {
    max-width: 1350px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* 標題 */
h1, h2, h3 {
    color: #354D38 !important;
    font-family: "Microsoft JhengHei", sans-serif;
}

/* 一般文字 */
p, label {
    font-family: "Microsoft JhengHei", sans-serif;
    color: #554B39;
}

/* 頂部招牌 */
.title-board {
    background: linear-gradient(135deg, #243F2D, #496345);
    border: 4px solid #C5A66A;
    border-radius: 22px;
    padding: 24px;
    color: #FFF2D5;
    text-align: center;
    box-shadow: 0 7px 15px #59452C33;
    margin-bottom: 25px;
}

.title-board h1 {
    color: #FFF0CC !important;
    font-size: 42px;
    margin: 0;
}

.title-board p {
    color: #E8D4A7;
    font-size: 19px;
    margin-bottom: 0;
}

/* 紙張卡片 */
.paper-card {
    background: linear-gradient(145deg, #FFFDF5, #F7EBD4);
    border: 2px solid #CBB783;
    border-radius: 20px;
    padding: 25px;
    box-shadow: 0 5px 12px #66512B22;
    margin-bottom: 18px;
}

/* 深綠色區塊 */
.green-card {
    background: linear-gradient(145deg, #294633, #405E43);
    border: 3px solid #C6A96B;
    border-radius: 20px;
    padding: 22px;
    color: #FFF3D9;
    margin-bottom: 18px;
}

.green-card h3,
.green-card p {
    color: #FFF3D9 !important;
}

/* 章節卡片 */
.chapter-card {
    background: #FFF9EC;
    border: 2px solid #D1B77E;
    border-radius: 17px;
    padding: 17px 10px;
    text-align: center;
    min-height: 180px;
    box-shadow: 0 4px 8px #59452C22;
    margin-bottom: 15px;
}

.chapter-icon {
    font-size: 35px;
}

.chapter-name {
    color: #354D38;
    font-size: 19px;
    font-weight: bold;
    margin-top: 8px;
}

.chapter-level {
    color: #927341;
    font-size: 14px;
}

/* 按鈕：提高文字對比與可讀性 */
.stButton > button {
    background: linear-gradient(135deg, #35563C, #496B4A) !important;
    color: #FFF8E8 !important;
    border: 2px solid #C9AA6B;
    border-radius: 13px;
    min-height: 56px;
    font-size: 19px !important;
    font-weight: bold;
    transition: 0.2s;
}

/* 強制按鈕內所有文字使用白色 */
.stButton > button p,
.stButton > button span,
.stButton > button div {
    color: #FFF8E8 !important;
    font-size: 19px !important;
    font-weight: bold !important;
}

/* 滑鼠移上去 */
.stButton > button:hover {
    background: #617A50 !important;
    color: #FFFFFF !important;
    border-color: #E4C98B;
}

/* 一般文字 */
.stApp p {
    font-size: 18px;
    line-height: 1.8;
}

/* 章節標題 */
.chapter-name {
    font-size: 20px;
    font-weight: bold;
    color: #263D2C;
}

/* 分隔線 */
hr {
    border-color: #D5C39D;
}


/* ===== 調查成績區塊美化 ===== */

/* 成績卡片 */
div[data-testid="stMetric"] {
    background: rgba(255, 250, 240, 0.97);
    border: 1px solid #D8C69A;
    border-radius: 16px;
    padding: 22px 18px;
    box-shadow: 0 4px 12px rgba(60, 70, 50, 0.10);
}

/* 成績標題 */
div[data-testid="stMetricLabel"] {
    color: #53634F !important;
    font-size: 19px !important;
    font-weight: 600 !important;
}

/* 分數數字 */
div[data-testid="stMetricValue"] {
    color: #294B36 !important;
    font-size: 30px !important;
    font-weight: 700 !important;
}

/* 調查結果標題 */
.stMarkdown h2 {
    color: #294B36 !important;
}

/* 成績鼓勵訊息 */
div[data-testid="stAlert"] {
    background-color: #F3F7EF !important;
    color: #405744 !important;
    border: 1px solid #D5E1CE !important;
    border-radius: 14px !important;
}


</style>
""", unsafe_allow_html=True)

# ==========================
# 追加辦公室背景
# ==========================

st.markdown(f"""
<style>
.stApp {{
    background-image:
        linear-gradient(
            rgba(255, 248, 235, 0.68),
            rgba(255, 248, 235, 0.68)
        ),
        url("data:image/png;base64,{bg_base64}");

    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    background-repeat: no-repeat;
}}
</style>
""", unsafe_allow_html=True)

# ==========================
# 文字與介面柔和化
# ==========================


# ==========================
# 文字與介面柔和化（修正版）
# ==========================

st.markdown("""
<style>

/* 一般內文：柔和暖木棕 */
.stMarkdown p,
.stMarkdown li {
    color: #75695B;
    font-size: 18px;
    line-height: 1.85;
}

/* 標題：森林綠 */
.stMarkdown h1,
.stMarkdown h2,
.stMarkdown h3,
.stMarkdown h4 {
    color: #405A46;
    letter-spacing: 1px;
    line-height: 1.5;
}

/* 奶油白文件卡片 */
.paper-card {
    background: #FFF9EE !important;
    border: 1px solid #D9C69B;
    border-radius: 18px;
    padding: 28px;
}

.paper-card h1,
.paper-card h2,
.paper-card h3 {
    color: #405A46 !important;
}

.paper-card p {
    color: #75695B !important;
}

/* 深綠色區域的文字 */
.hero,
.hero h1,
.hero h2,
.hero h3,
.hero p {
    color: #FFF3D8 !important;
}

/* 按鈕 */
.stButton button {
    color: #FFF9EE !important;
}

/* 說明文字 */
.stCaption {
    color: #8A7966 !important;
}

</style>
""", unsafe_allow_html=True)



# ==========================
# 2. 遊戲標題
# ==========================

st.markdown("""
<div class="title-board">
    <h1>🔎 內控實驗室</h1>

<p style="color: #F6E7C5 !important; font-size: 21px; font-weight: 600;">✦ 公司的守門人 ✦</p>
<p style="color: #FFF9EE !important; font-size: 18px;">歡迎來到公司內部控制調查室，今天也要仔細查核每一份文件！</p>

</div>
""", unsafe_allow_html=True)

# 修正首頁標題文字顏色
st.markdown("""
<style>
.title-board p:nth-of-type(1) {
    color: #F6E7C5 !important;
    font-size: 21px !important;
    font-weight: 600 !important;
}

.title-board p:nth-of-type(2) {
    color: #FFF9EE !important;
    font-size: 18px !important;
}
</style>
""", unsafe_allow_html=True)



# ==========================
# 3. 頁面導覽
# ==========================

# 初始化遊戲狀態，避免首次進入或切換頁面時缺少成績變數
if "page" not in st.session_state:
    st.session_state.page = "首頁"

st.session_state.setdefault("case_submitted", False)
st.session_state.setdefault("case_answer", None)
st.session_state.setdefault("case_solution", None)
st.session_state.setdefault("total_score", 0)
st.session_state.setdefault("evidence_score", 0)
st.session_state.setdefault("answer_score", 0)
st.session_state.setdefault("solution_score", 0)

# 第二章：付款確認的獨立作答狀態
st.session_state.setdefault("payment_submitted", False)
st.session_state.setdefault("payment_review1", False)
st.session_state.setdefault("payment_review2", False)
st.session_state.setdefault("payment_review3", False)
st.session_state.setdefault("payment_answer", None)
st.session_state.setdefault("payment_solution", None)

# 第三章：授權與分工
st.session_state.setdefault("ctrl3_submitted", False)
st.session_state.setdefault("ctrl3_evidence1", False)
st.session_state.setdefault("ctrl3_evidence2", False)
st.session_state.setdefault("ctrl3_evidence3", False)

# 第四章：例外與補件
st.session_state.setdefault("ex4_submitted", False)
st.session_state.setdefault("ex4_evidence1", False)
st.session_state.setdefault("ex4_evidence2", False)
st.session_state.setdefault("ex4_evidence3", False)
st.session_state.setdefault("ch5_submitted", False)
st.session_state.setdefault("ch6_submitted", False)
st.session_state.setdefault("chapter_scores", {})

def reset_payment_chapter():
    """重設第二章付款確認的作答狀態。"""
    st.session_state.payment_submitted = False
    st.session_state.payment_review1 = False
    st.session_state.payment_review2 = False
    st.session_state.payment_review3 = False
    st.session_state.payment_answer = None
    st.session_state.payment_solution = None
    st.session_state.payment_answer_widget = None
    st.session_state.payment_solution_widget = None
    st.session_state.pop("chapter_attempt_id_2", None)


def reset_case_state():
    """清除 PO-001 的作答、證據標記與成績，供重新挑戰使用。"""
    st.session_state.case_submitted = False
    st.session_state.case_answer = None
    st.session_state.case_solution = None
    st.session_state.total_score = 0
    st.session_state.evidence_score = 0
    st.session_state.answer_score = 0
    st.session_state.solution_score = 0
    st.session_state.po001_evidence1 = False
    st.session_state.po001_evidence2 = False
    st.session_state.po001_evidence3 = False
    st.session_state.case_answer_widget = None
    st.session_state.case_solution_widget = None
    st.session_state.pop("chapter_attempt_id_1", None)

if st.session_state.page == "首頁":

    left, right = st.columns([1, 2])

    with left:

        st.markdown("""
        <div class="green-card">
            <h3>📬 任務信箱</h3>
            <p>查看公司交付的調查任務</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("📨 任務信箱", use_container_width=True):
            st.session_state.page = "任務信箱"
            st.rerun()

        if st.button("📄 交易文件", use_container_width=True):
            st.session_state.page = "交易文件"
            st.rerun()

        if st.button("📒 查核筆記", use_container_width=True):
            st.session_state.page = "查核筆記"
            st.rerun()

    with right:

        st.markdown("""
        <div class="paper-card">
            <h2>☀️ 今日任務</h2>
            <h2>🔍 付款異常調查</h2>
            <p>
            公司收到一筆付款申請，請你仔細查閱相關文件，
            找出可能存在的內部控制問題。
            </p>
            <p>📌 任務類型：採購與付款循環</p>
            <p>📌 調查難度：基礎</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("🚀 開始調查", use_container_width=True):
            st.session_state.page = "案件調查"
            st.rerun()

    # ==========================
    # 學習歷程入口：不必完成六章即可隨時查看
    # ==========================
    st.markdown("""
    <div class="green-card">
        <h3>📊 學習歷程</h3>
        <p>查看各章完成狀態、挑戰成績、完成時間與歷史紀錄。</p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("📊 查看我的學習歷程", key="home_learning_history", use_container_width=True):
        st.session_state.page = "通關總結"
        st.rerun()


    # ==========================
    # 4. 六大章節
    # ==========================

    st.markdown("## 📚 內控學習旅程")
    st.markdown("沿著學習旅程，逐步成為公司的守門人。")

    chapters = [
        ("📄", "第一章", "文件核對", "基礎"),
        ("💰", "第二章", "付款確認", "基礎"),
        ("⚙️", "第三章", "授權與分工", "中階"),
        ("📋", "第四章", "例外與補件", "中階"),
        ("🔎", "第五章", "跨筆交易", "進階"),
        ("🏆", "第六章", "綜合案件", "進階")
    ]

    cols = st.columns(3)

    for i, chapter in enumerate(chapters):

        with cols[i % 3]:

            st.markdown(f"""
            <div class="chapter-card">
                <div class="chapter-icon">{chapter[0]}</div>
                <div class="chapter-name">
                    {chapter[1]}：{chapter[2]}
                </div>
                <div class="chapter-level">
                    ✦ 難度：{chapter[3]} ✦
                </div>
            </div>
            """, unsafe_allow_html=True)

            if st.button(
                f"進入{chapter[1]}",
                key=f"chapter_{i}",
                use_container_width=True
            ):
                chapter_page_map = {
                    "文件核對": "案件調查",
                    "付款確認": "付款確認",
                    "授權與分工": "授權與分工",
                    "例外與補件": "例外與補件",
                    "跨筆交易": "跨筆交易",
                    "綜合案件": "綜合案件",
                }
                st.session_state.page = chapter_page_map[chapter[2]]
                st.rerun()


    st.markdown("---")
    st.markdown(
        "<p style='text-align:center;color:#927D59;'>"
        "☕ 內控實驗室｜公司的守門人 ☕"
        "</p>",
        unsafe_allow_html=True
    )


# ==========================

# ==========================
# 5. 案件調查系統
# ==========================


elif st.session_state.page == "任務信箱":

    st.markdown("## 📬 任務信箱")
    st.markdown("### 📋 公司交付的調查任務")

    st.info("""
    **今日任務：付款異常調查**

    案件編號：PO-001

    任務內容：
    核對採購單、驗收單及廠商發票，
    找出文件之間可能存在的異常。
    """)

    if st.button("🚀 前往案件調查"):
        st.session_state.page = "案件調查"
        st.rerun()

    if st.button("⬅ 返回遊戲首頁"):
        st.session_state.page = "首頁"
        st.rerun()


elif st.session_state.page == "交易文件":

    st.markdown("## 📄 交易文件")
    st.markdown("### 📁 PO-001 案件文件")

    tab1, tab2, tab3 = st.tabs([
        "📄 採購單",
        "📦 驗收單",
        "🧾 廠商發票"
    ])

    with tab1:
        st.write("採購單數量：10 張")
        st.write("採購金額：50,000 元")

    with tab2:
        st.write("驗收數量：10 張")
        st.write("驗收金額：50,000 元")

    with tab3:
        st.write("發票數量：12 張")
        st.write("發票金額：55,000 元")

    if st.button("⬅ 返回遊戲首頁"):
        st.session_state.page = "首頁"
        st.rerun()


elif st.session_state.page == "查核筆記":

    st.markdown("## 📒 查核筆記")
    st.markdown("### 📚 內部控制知識")

    st.markdown("""
    **一、採購與付款循環**

    1. 核對採購單與驗收單。
    2. 確認實際驗收數量。
    3. 核對廠商發票金額。
    4. 付款前進行文件審核。

    **二、常見內部控制風險**

    - 發票數量與驗收數量不一致。
    - 重複請款。
    - 未經核准即進行付款。

    **三、查核重點**

    採購、驗收與付款應有適當的文件核對程序。
    """)

    if st.button("⬅ 返回遊戲首頁"):
        st.session_state.page = "首頁"
        st.rerun()

elif st.session_state.page == "付款確認":

    st.markdown("## 💰 第二章：付款確認")
    st.markdown("### 📁 案件編號：PAY-002｜辦公設備付款申請")
    st.markdown("""
    <div class="paper-card">
        <h3>📨 新的付款審核任務</h3>
        <p>採購部門已完成辦公椅採購及驗收，財務部收到廠商請款資料，準備安排付款。</p>
        <p>你的任務是確認付款對象、應付金額，以及額外費用是否具有核准與佐證。</p>
        <p>📌 查核身分：付款流程內部控制查核人員</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## 📂 第一關：閱讀付款資料")
    doc1, doc2, doc3 = st.tabs(["📄 採購與驗收摘要", "🧾 廠商請款單", "💳 付款申請單"])
    with doc1:
        st.markdown("**採購及驗收紀錄**")
        st.write("採購廠商：宏昇辦公設備有限公司")
        st.write("採購品項：辦公椅 10 張")
        st.write("核准採購總額：新臺幣 25,000 元")
        st.write("實際驗收：10 張，驗收紀錄完整")
        st.success("採購與驗收資料相符")
    with doc2:
        st.markdown("**廠商請款單 INV-2026-208**")
        st.write("請款廠商：宏昇辦公設備有限公司")
        st.write("辦公椅貨款：新臺幣 25,000 元")
        st.write("另列運送費：新臺幣 5,000 元")
        st.write("請款合計：新臺幣 30,000 元")
        st.warning("請款單列有 5,000 元運送費，但目前資料夾沒有運送費核准紀錄或相關佐證。")
    with doc3:
        st.markdown("**財務付款申請單 PAY-002**")
        st.write("申請付款對象：宏昇辦公設備有限公司")
        st.write("申請付款金額：新臺幣 30,000 元")
        st.write("預定付款日：2026 年 12 月 20 日")
        st.write("付款申請狀態：部門主管已簽核")
        st.info("主管簽核代表付款申請已經過內部核准，但不代表未經證明的額外費用就一定合理。")

    st.markdown("---")
    st.markdown("## 🔎 第二關：完成付款前查核")
    st.caption("請勾選你已實際核對的項目。每完成一項可取得部分分數。")
    review1 = st.checkbox("已核對付款對象與採購廠商名稱是否一致", key="payment_review1", disabled=st.session_state.payment_submitted)
    review2 = st.checkbox("已核對採購、驗收與請款金額", key="payment_review2", disabled=st.session_state.payment_submitted)
    review3 = st.checkbox("已確認額外運送費是否有合約依據、核准紀錄及佐證", key="payment_review3", disabled=st.session_state.payment_submitted)

    st.markdown("---")
    st.markdown("## 🧠 第三關：判斷付款風險")
    payment_answer = st.radio(
        "依照目前資料，這筆付款最需要注意的問題是？",
        [
            "A. 請款總額比已核准採購金額多出 5,000 元，且額外運送費缺乏佐證",
            "B. 付款廠商與採購廠商不同",
            "C. 商品尚未完成驗收",
            "D. 付款申請完全沒有主管簽核"
        ], index=None, key="payment_answer_widget",
        disabled=st.session_state.payment_submitted
    )

    st.markdown("## 📝 第四關：提出付款處理方式")
    payment_solution = st.radio(
        "你認為查核人員應如何處理？",
        [
            "A. 因主管已簽核，直接支付 30,000 元",
            "B. 自行刪除請款單上的運送費，不通知相關人員",
            "C. 不需查核，直接支付 25,000 元",
            "D. 先暫緩付款，確認運送費的合約依據、核准及佐證；釐清後再依正確資料辦理"
        ], index=None, key="payment_solution_widget",
        disabled=st.session_state.payment_submitted
    )

    if not st.session_state.payment_submitted:
        if st.button("📨 提交第二章查核結果", use_container_width=True):
            if payment_answer is None or payment_solution is None:
                st.warning("請完成付款風險判斷及處理方式。")
            elif not (review1 or review2 or review3):
                st.warning("請至少完成一項付款前查核並勾選標記。")
            else:
                st.session_state.payment_submitted = True
                st.session_state.payment_answer = payment_answer
                st.session_state.payment_solution = payment_solution
                st.rerun()

    if st.session_state.payment_submitted:
        evidence_score_2 = round((int(st.session_state.payment_review1) + int(st.session_state.payment_review2) + int(st.session_state.payment_review3)) / 3 * 20)
        answer_score_2 = 40 if st.session_state.payment_answer.startswith("A.") else 0
        solution_score_2 = 40 if st.session_state.payment_solution.startswith("D.") else 0
        total_score_2 = evidence_score_2 + answer_score_2 + solution_score_2
        st.session_state.chapter_scores[2] = total_score_2
        record_chapter_result(2, total_score_2)

        st.markdown("---")
        st.markdown("## 🏆 第二章查核結果")
        if answer_score_2:
            st.success("付款風險判斷正確！你發現了缺乏佐證的額外費用。")
        else:
            st.error("付款風險判斷需要修正，請閱讀下方解析。")
        if solution_score_2:
            st.success("處理方式正確！先查明額外費用，再依正確資料辦理付款。")
        else:
            st.error("處理方式需要修正，不能只因已有主管簽核就忽略費用疑點。")

        st.metric("本章總分", f"{total_score_2} / 100 分")
        st.progress(total_score_2 / 100)
        score_cols = st.columns(3)
        score_cols[0].metric("查核標記", f"{evidence_score_2} / 20")
        score_cols[1].metric("風險判斷", f"{answer_score_2} / 40")
        score_cols[2].metric("處理方式", f"{solution_score_2} / 40")

        st.markdown("### 📚 內部控制知識解析")
        st.info("""
        **本案關鍵：請款金額與已核准採購金額不同。**

        - 已核准採購及驗收金額：25,000 元。
        - 廠商另列運送費：5,000 元。
        - 請款總額：30,000 元。

        目前沒有運送費的合約依據、核准紀錄或其他佐證，因此不能直接認定這筆額外費用合理。

        **正確查核程序：**
        1. 暫緩有疑義的付款申請。
        2. 向採購、申請部門及廠商確認運送費的原因與約定。
        3. 取得合約、報價、核准紀錄或其他適當證明。
        4. 確認資料正確並完成必要核准後，再依公司程序辦理付款。

        **控制觀念：** 主管簽核是付款控制的一環，仍須確認付款金額有合理依據及完整文件支持。
        """)
        if total_score_2 == 100:
            st.success("🌟 太棒了！你已掌握付款前的核心查核重點！")
        elif total_score_2 >= 60:
            st.info("🌱 做得不錯！再複習額外費用的核准與佐證要求。")
        else:
            st.warning("📖 別灰心！閱讀解析後可以重新挑戰。")

        st.button(
            "🔄 重新挑戰第二章",
            use_container_width=True,
            on_click=reset_payment_chapter
        )
        if st.button("➡️ 前往第三章：授權與分工", use_container_width=True):
            st.session_state.page = "授權與分工"
            st.rerun()

    st.markdown("---")
    if st.button("⬅ 返回遊戲首頁"):
        st.session_state.page = "首頁"
        st.rerun()


elif st.session_state.page == "授權與分工":
    st.markdown("## ⚙️ 第三章：授權與分工")
    st.markdown("### 📁 案件編號：CTRL-003｜採購流程職務分工查核")
    st.markdown("""
    <div class="paper-card">
        <h3>📨 新的內控查核任務</h3>
        <p>公司內部稽核發現，某筆設備採購從提出需求、核准、驗收至付款，可能由少數人員經手。</p>
        <p>你的任務是辨識職務未適當分離所造成的風險，並提出合理改善方式。</p>
        <p>📌 查核身分：內部控制查核人員</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## 📂 第一關：閱讀人員分工紀錄")
    t1, t2, t3 = st.tabs(["📄 採購申請紀錄", "📦 驗收紀錄", "💳 付款紀錄"])
    with t1:
        st.write("採購需求提出人：王員")
        st.write("採購核准人：王員")
        st.write("採購訂單建立人：王員")
        st.warning("同一人提出需求、核准需求並建立訂單，缺乏適當的覆核。")
    with t2:
        st.write("到貨驗收人：王員")
        st.write("驗收紀錄登錄人：王員")
        st.warning("採購經辦人同時負責驗收，可能無法保持客觀。")
    with t3:
        st.write("付款資料建檔人：王員")
        st.write("付款覆核人：財務主管李員")
        st.success("付款前仍有另一位主管覆核，但前段流程的職務分工仍有缺失。")

    st.markdown("---")
    st.markdown("## 🔎 第二關：標記已查核項目")
    st.caption("每完成一項查核標記可取得部分分數。")
    c1 = st.checkbox("已確認採購需求與核准由誰負責", key="ctrl3_evidence1", disabled=st.session_state.get("ctrl3_submitted", False))
    c2 = st.checkbox("已確認採購與驗收是否由不同人員執行", key="ctrl3_evidence2", disabled=st.session_state.get("ctrl3_submitted", False))
    c3 = st.checkbox("已確認付款前是否有獨立覆核", key="ctrl3_evidence3", disabled=st.session_state.get("ctrl3_submitted", False))

    st.markdown("---")
    st.markdown("## 🧠 第三關：判斷主要內控缺失")
    ctrl3_answer = st.radio(
        "依照人員分工紀錄，最主要的內控風險是？",
        [
            "A. 付款日期安排在月底",
            "B. 採購文件使用紙本而非電子檔",
            "C. 同一人經手多個不相容職務，缺乏適當職務分工",
            "D. 財務主管在付款前進行覆核"
        ],
        index=None, key="ctrl3_answer_widget",
        disabled=st.session_state.get("ctrl3_submitted", False)
    )

    st.markdown("## 📝 第四關：提出改善方式")
    ctrl3_solution = st.radio(
        "下列哪一項最能改善本案的職務分工風險？",
        [
            "A. 讓王員繼續處理全部流程，以提高效率",
            "B. 取消付款前的主管覆核",
            "C. 只要求王員在每份文件上再次簽名",
            "D. 將需求提出、核准、採購、驗收及付款建檔適當分由不同人員負責，並保留覆核紀錄"
        ],
        index=None, key="ctrl3_solution_widget",
        disabled=st.session_state.get("ctrl3_submitted", False)
    )

    if not st.session_state.get("ctrl3_submitted", False):
        if st.button("📨 提交第三章查核結果", use_container_width=True):
            if ctrl3_answer is None or ctrl3_solution is None:
                st.warning("請完成主要內控缺失判斷及改善方式。")
            elif not (c1 or c2 or c3):
                st.warning("請至少完成一項查核標記。")
            else:
                st.session_state.ctrl3_submitted = True
                st.session_state.ctrl3_answer = ctrl3_answer
                st.session_state.ctrl3_solution = ctrl3_solution
                st.rerun()

    if st.session_state.get("ctrl3_submitted", False):
        ev_score = round(sum([st.session_state.ctrl3_evidence1, st.session_state.ctrl3_evidence2, st.session_state.ctrl3_evidence3]) / 3 * 20)
        ans_score = 40 if st.session_state.ctrl3_answer.startswith("C.") else 0
        sol_score = 40 if st.session_state.ctrl3_solution.startswith("D.") else 0
        total = ev_score + ans_score + sol_score
        st.session_state.chapter_scores[3] = total
        record_chapter_result(3, total)

        st.markdown("---")
        st.markdown("## 🏆 第三章查核結果")
        st.metric("本章總分", f"{total} / 100 分")
        st.progress(total / 100)
        cols = st.columns(3)
        cols[0].metric("查核標記", f"{ev_score} / 20")
        cols[1].metric("缺失判斷", f"{ans_score} / 40")
        cols[2].metric("改善方式", f"{sol_score} / 40")

        if ans_score:
            st.success("缺失判斷正確！你辨識出職務未適當分離的風險。")
        else:
            st.error("缺失判斷需要修正。")
        if sol_score:
            st.success("改善方式正確！不同職務應適當分工並留下覆核紀錄。")
        else:
            st.error("改善方式需要修正。")

        st.info("""
        **本案解析：**
        - 王員同時提出需求、核准、建立採購單及執行驗收，職務過度集中。
        - 職務分工不足可能增加錯誤未被發現、舞弊或不當交易的風險。
        - 改善方式是依組織規模與人力配置，將申請、核准、採購、驗收及付款等不相容職務適當分離。
        - 若人力有限，應增加主管獨立覆核、定期抽查及完整的作業軌跡作為補償性控制。
        """)
        if st.button("🔄 重新挑戰第三章", use_container_width=True):
            for key in [
                "ctrl3_evidence1", "ctrl3_evidence2", "ctrl3_evidence3",
                "ctrl3_answer_widget", "ctrl3_solution_widget",
                "ctrl3_answer", "ctrl3_solution", "ctrl3_submitted"
            ]:
                st.session_state.pop(key, None)
            st.session_state.pop("chapter_attempt_id_3", None)
            st.rerun()
        if st.button("➡️ 前往第四章：例外與補件", use_container_width=True):
            st.session_state.page = "例外與補件"
            st.rerun()

    st.markdown("---")
    if st.button("⬅ 返回遊戲首頁"):
        st.session_state.page = "首頁"
        st.rerun()


elif st.session_state.page == "例外與補件":
    st.markdown("## 📋 第四章：例外與補件")
    st.markdown("### 📁 案件編號：EXC-004｜文件缺漏與例外費用查核")
    st.markdown("""
    <div class="paper-card">
        <h3>📨 新的例外交易查核任務</h3>
        <p>公司收到一筆設備維修請款。請款資料包含原核准維修費及額外的緊急處理費，然而目前文件資料並不完整。</p>
        <p>你的任務是找出文件缺漏，判斷應補充的證明，並提出適當處理方式。</p>
        <p>📌 查核身分：例外交易內部控制查核人員</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## 📂 第一關：閱讀交易文件")
    ex1, ex2, ex3 = st.tabs(["📄 維修申請與核准單", "🧾 廠商請款單", "📎 補充資料夾"])
    with ex1:
        st.write("申請部門：資訊部")
        st.write("維修項目：伺服器設備維修")
        st.write("原核准維修費：新臺幣 18,000 元")
        st.write("核准紀錄：部門主管已核准原維修項目及金額")
        st.success("原維修費有申請及核准紀錄。")
    with ex2:
        st.write("廠商：安信資訊服務有限公司")
        st.write("原核准維修費：新臺幣 18,000 元")
        st.write("另列緊急處理費：新臺幣 6,000 元")
        st.write("請款總額：新臺幣 24,000 元")
        st.warning("額外緊急處理費未見事前核准或服務內容明細。")
    with ex3:
        st.write("目前資料夾內有維修申請單及原核准紀錄。")
        st.write("尚未提供緊急處理工作紀錄、費用計算明細或追加核准文件。")
        st.info("例外費用不一定不合理，但必須取得適當資料確認其必要性與核准情形。")

    st.markdown("---")
    st.markdown("## 🔎 第二關：標記已查核項目")
    st.caption("每完成一項查核標記可取得部分分數。")
    ex_e1 = st.checkbox("已核對原維修申請及核准金額", key="ex4_evidence1", disabled=st.session_state.ex4_submitted)
    ex_e2 = st.checkbox("已核對請款單中的額外緊急處理費", key="ex4_evidence2", disabled=st.session_state.ex4_submitted)
    ex_e3 = st.checkbox("已確認補充資料夾缺少工作紀錄、費用明細及追加核准", key="ex4_evidence3", disabled=st.session_state.ex4_submitted)

    st.markdown("---")
    st.markdown("## 🧠 第三關：判斷主要異常")
    ex_answer = st.radio(
        "依照目前資料，最需要注意的問題是？",
        [
            "A. 原維修費已經主管核准",
            "B. 額外緊急處理費 6,000 元缺乏工作紀錄、費用明細及追加核准",
            "C. 請款單使用紙本格式",
            "D. 廠商提供了維修服務"
        ],
        index=None, key="ex4_answer_widget",
        disabled=st.session_state.ex4_submitted
    )

    st.markdown("## 📝 第四關：提出處理方式")
    ex_solution = st.radio(
        "如果發現上述異常，你認為應如何處理？",
        [
            "A. 直接依請款總額 24,000 元付款",
            "B. 直接刪除額外費用，不留下處理紀錄",
            "C. 因為原維修費已核准，所以不必再查核",
            "D. 暫緩有疑義的額外費用，向相關人員取得工作紀錄、費用明細及追加核准，再重新審核"
        ],
        index=None, key="ex4_solution_widget",
        disabled=st.session_state.ex4_submitted
    )

    if not st.session_state.ex4_submitted:
        if st.button("📨 提交第四章查核結果", use_container_width=True):
            if ex_answer is None or ex_solution is None:
                st.warning("請完成異常判斷及處理方式。")
            elif not (ex_e1 or ex_e2 or ex_e3):
                st.warning("請至少完成一項查核標記。")
            else:
                st.session_state.ex4_submitted = True
                st.session_state.ex4_answer = ex_answer
                st.session_state.ex4_solution = ex_solution
                st.rerun()

    if st.session_state.ex4_submitted:
        evidence_score_4 = round((int(st.session_state.ex4_evidence1) + int(st.session_state.ex4_evidence2) + int(st.session_state.ex4_evidence3)) / 3 * 20)
        answer_score_4 = 40 if st.session_state.ex4_answer.startswith("B.") else 0
        solution_score_4 = 40 if st.session_state.ex4_solution.startswith("D.") else 0
        total_score_4 = evidence_score_4 + answer_score_4 + solution_score_4
        st.session_state.chapter_scores[4] = total_score_4
        record_chapter_result(4, total_score_4)

        st.markdown("---")
        st.markdown("## 🏆 第四章查核結果")
        st.metric("本章總分", f"{total_score_4} / 100 分")
        st.progress(total_score_4 / 100)
        score_cols_4 = st.columns(3)
        score_cols_4[0].metric("查核標記", f"{evidence_score_4} / 20")
        score_cols_4[1].metric("異常判斷", f"{answer_score_4} / 40")
        score_cols_4[2].metric("處理方式", f"{solution_score_4} / 40")

        if answer_score_4:
            st.success("異常判斷正確！你發現額外費用缺少必要佐證。")
        else:
            st.error("異常判斷需要修正，請留意額外費用是否有完整文件支持。")
        if solution_score_4:
            st.success("處理方式正確！應先補齊資料並完成審核，再決定是否付款。")
        else:
            st.error("處理方式需要修正，不應在資料不足時直接支付有疑義的費用。")

        st.info("""
        **本案解析：**
        - 原維修費 18,000 元已有申請及主管核准紀錄。
        - 請款單另列 6,000 元緊急處理費，但缺少工作紀錄、費用明細及追加核准。
        - 查核人員應先確認額外服務是否確實發生、費用如何計算，以及是否依程序取得核准。
        - 在取得適當佐證並完成審核前，不應直接支付有疑義的額外費用。
        """)
        if st.button("🔄 重新挑戰第四章", use_container_width=True):
            for key in [
                "ex4_evidence1", "ex4_evidence2", "ex4_evidence3",
                "ex4_answer_widget", "ex4_solution_widget",
                "ex4_answer", "ex4_solution", "ex4_submitted"
            ]:
                st.session_state.pop(key, None)
            st.session_state.pop("chapter_attempt_id_4", None)
            st.rerun()
        if st.button("➡️ 前往第五章：跨筆交易", use_container_width=True):
            st.session_state.page = "跨筆交易"
            st.rerun()

    st.markdown("---")
    if st.button("⬅ 返回遊戲首頁"):
        st.session_state.page = "首頁"
        st.rerun()


elif st.session_state.page == "跨筆交易":
    st.markdown("## 🔎 第五章：跨筆交易")
    st.markdown("### 📁 案件編號：AP-005｜供應商請款與付款紀錄比對")
    st.markdown("""
    <div class="paper-card">
        <h3>📨 新的跨筆交易查核任務</h3>
        <p>財務部近期整理供應商付款清冊時，發現同一供應商在短時間內有多筆相近金額的請款。</p>
        <p>你的任務是交叉比對請款單、付款紀錄及驗收資料，判斷是否存在重複請款或重複付款風險。</p>
        <p>📌 查核身分：應付帳款與付款流程查核人員</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## 📂 第一關：閱讀跨筆交易資料")
    t5a, t5b, t5c = st.tabs(["🧾 供應商請款清冊", "💳 銀行付款紀錄", "📦 驗收與採購資料"])
    with t5a:
        st.markdown("**供應商：永信資訊設備有限公司**")
        st.write("請款單 INV-7788｜日期：2026/12/02｜金額：18,600 元｜品項：網路設備")
        st.write("請款單 INV-7788｜日期：2026/12/09｜金額：18,600 元｜品項：網路設備")
        st.write("請款單 INV-7812｜日期：2026/12/11｜金額：9,200 元｜品項：耗材")
        st.warning("INV-7788 出現兩筆相同單號、相同供應商及相同金額的請款紀錄。")
    with t5b:
        st.write("2026/12/05｜付款編號 PAY-1205｜永信資訊設備有限公司｜18,600 元｜已付款")
        st.write("2026/12/12｜付款編號 PAY-1212｜永信資訊設備有限公司｜18,600 元｜待付款")
        st.write("2026/12/15｜付款編號 PAY-1215｜永信資訊設備有限公司｜9,200 元｜待付款")
        st.info("其中一筆 18,600 元已完成付款，另一筆相同金額的請款仍在待付款清單。")
    with t5c:
        st.write("採購單 PO-7788：網路設備 1 批，核准金額 18,600 元。")
        st.write("驗收單 GR-7788：網路設備 1 批，驗收完成，驗收日期 2026/12/04。")
        st.write("採購單 PO-7812：耗材 1 批，核准金額 9,200 元。")
        st.write("驗收單 GR-7812：耗材已驗收完成。")
        st.success("目前資料僅支持一筆 18,600 元網路設備採購及驗收。")

    st.markdown("---")
    st.markdown("## 🔎 第二關：標記已查核項目")
    st.caption("請勾選你已完成交叉核對的項目；每完成一項可取得部分分數。")
    p5e1 = st.checkbox("已比對請款清冊中的供應商、發票單號及金額", key="ch5_evidence1", disabled=st.session_state.get("ch5_submitted", False))
    p5e2 = st.checkbox("已比對付款紀錄，確認相同金額是否曾經支付", key="ch5_evidence2", disabled=st.session_state.get("ch5_submitted", False))
    p5e3 = st.checkbox("已比對採購單與驗收單，確認實際交易筆數", key="ch5_evidence3", disabled=st.session_state.get("ch5_submitted", False))

    st.markdown("---")
    st.markdown("## 🧠 第三關：判斷跨筆交易異常")
    p5answer = st.radio(
        "依照三類資料交叉比對，最需要注意的異常是？",
        [
            "A. INV-7788 疑似重複請款，且其中一筆已付款、另一筆仍待付款",
            "B. INV-7812 的金額低於 18,600 元，因此一定有錯誤",
            "C. 同一供應商在同一個月有多筆交易，因此全部都不合理",
            "D. 驗收單已完成簽核，所以所有請款都可以直接付款"
        ], index=None, key="ch5_answer_widget", disabled=st.session_state.get("ch5_submitted", False)
    )

    st.markdown("## 📝 第四關：提出處理方式")
    p5solution = st.radio(
        "面對疑似重複請款，你認為應如何處理？",
        [
            "A. 先將兩筆款項都付款，之後再請供應商退款",
            "B. 直接刪除其中一筆請款資料，不必留下紀錄",
            "C. 暫停第二筆待付款項，向供應商及內部承辦人確認，核對原始發票、採購與付款紀錄，完成查證後留下處理紀錄",
            "D. 因為兩筆金額相同，直接認定兩筆都是正確交易"
        ], index=None, key="ch5_solution_widget", disabled=st.session_state.get("ch5_submitted", False)
    )

    if not st.session_state.get("ch5_submitted", False):
        if st.button("📨 提交第五章查核結果", use_container_width=True):
            if p5answer is None or p5solution is None:
                st.warning("請完成異常判斷及處理方式。")
            elif not (p5e1 or p5e2 or p5e3):
                st.warning("請至少完成一項跨筆交易查核標記。")
            else:
                st.session_state.ch5_submitted = True
                st.session_state.ch5_answer = p5answer
                st.session_state.ch5_solution = p5solution
                st.rerun()

    if st.session_state.get("ch5_submitted", False):
        ev5 = round((int(st.session_state.ch5_evidence1) + int(st.session_state.ch5_evidence2) + int(st.session_state.ch5_evidence3)) / 3 * 20)
        ans5 = 40 if st.session_state.ch5_answer.startswith("A.") else 0
        sol5 = 40 if st.session_state.ch5_solution.startswith("C.") else 0
        total5 = ev5 + ans5 + sol5
        st.session_state.chapter_scores[5] = total5
        record_chapter_result(5, total5)
        st.markdown("---")
        st.markdown("## 🏆 第五章查核結果")
        st.metric("本章總分", f"{total5} / 100 分")
        st.progress(total5 / 100)
        c5 = st.columns(3)
        c5[0].metric("查核標記", f"{ev5} / 20")
        c5[1].metric("異常判斷", f"{ans5} / 40")
        c5[2].metric("處理方式", f"{sol5} / 40")
        if ans5:
            st.success("異常判斷正確！你發現同一請款單可能被重複請款。")
        else:
            st.error("異常判斷需要修正，請同時比對請款、付款及驗收資料。")
        if sol5:
            st.success("處理方式正確！應先暫停疑義款項並完成查證與紀錄。")
        else:
            st.error("處理方式需要修正，不應在未查證前付款或直接刪除紀錄。")
        st.info("""
        **本案解析：**
        - INV-7788 在請款清冊出現兩次，供應商、單號及金額均相同。
        - 付款紀錄顯示第一筆 18,600 元已付款，第二筆仍待付款。
        - 採購單及驗收單只支持一筆網路設備交易，因此第二筆請款具有重複請款風險。
        - 查核人員應暫停疑義款項，向供應商及內部承辦人查證，核對原始憑證與付款紀錄，並保留調查及核准軌跡。

        **控制觀念：** 透過供應商、發票號碼、日期、金額及付款紀錄進行跨筆比對，可降低重複請款及重複付款風險。相同金額本身不代表一定重複，仍須取得原始文件查證。
        """)
        if st.button("🔄 重新挑戰第五章", use_container_width=True):
            for k in ["ch5_evidence1", "ch5_evidence2", "ch5_evidence3", "ch5_answer_widget", "ch5_solution_widget", "ch5_answer", "ch5_solution", "ch5_submitted"]:
                st.session_state.pop(k, None)
            st.session_state.pop("chapter_attempt_id_5", None)
            st.rerun()
        if st.button("➡️ 前往第六章：綜合案件", use_container_width=True):
            st.session_state.page = "綜合案件"
            st.rerun()

    st.markdown("---")
    if st.button("⬅ 返回遊戲首頁"):
        st.session_state.page = "首頁"
        st.rerun()


elif st.session_state.page == "綜合案件":
    st.markdown("## 🏆 第六章：綜合案件")
    st.markdown("### 📁 案件編號：AUD-006｜辦公設備採購付款綜合調查")
    st.markdown("""
    <div class="paper-card">
        <h3>📨 最終調查任務</h3>
        <p>公司內部稽核收到一筆辦公設備採購付款案件的異常通報。案件涉及採購核准、驗收、職務分工、額外費用及付款紀錄。</p>
        <p>你需要整合前面學到的文件核對、付款確認、職務分工及例外處理觀念，判斷主要風險並提出完整處理方案。</p>
        <p>📌 查核身分：內部稽核調查員</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## 📂 第一關：閱讀綜合案件資料")
    f6a, f6b, f6c, f6d = st.tabs(["📄 採購與驗收", "🧾 請款與付款", "👥 人員分工", "📎 補充紀錄"])
    with f6a:
        st.write("採購單 PO-906：辦公設備 8 台，核准金額 80,000 元。")
        st.write("驗收單 GR-906：實際驗收 8 台，驗收金額 80,000 元。")
        st.success("採購數量與驗收數量相符。")
    with f6b:
        st.write("廠商請款單 INV-906：設備款 80,000 元，另列加急處理費 12,000 元，合計 92,000 元。")
        st.write("付款申請單：申請支付 92,000 元，狀態為待付款。")
        st.warning("加急處理費 12,000 元未附合約約定、服務明細或追加核准。")
    with f6c:
        st.write("需求提出人：陳員。")
        st.write("採購核准人：陳員。")
        st.write("採購單建立人及驗收紀錄登錄人：陳員。")
        st.write("付款覆核人：財務主管林員。")
        st.warning("陳員同時負責需求提出、核准、採購及驗收，前段職務分工不足。")
    with f6d:
        st.write("目前僅有原採購單、驗收單及廠商請款單。")
        st.write("未提供加急處理服務紀錄、費用計算明細及追加核准文件。")
        st.write("系統付款狀態：尚未付款。")
        st.info("付款尚未執行，仍有機會在付款前完成查證與控制補強。")

    st.markdown("---")
    st.markdown("## 🔎 第二關：標記已完成的綜合查核")
    st.caption("請依照你實際檢查的資料勾選；每完成一項可取得部分分數。")
    f6e1 = st.checkbox("已核對採購單、驗收單及請款金額", key="ch6_evidence1", disabled=st.session_state.get("ch6_submitted", False))
    f6e2 = st.checkbox("已檢查加急處理費的服務明細、合約依據及追加核准是否齊全", key="ch6_evidence2", disabled=st.session_state.get("ch6_submitted", False))
    f6e3 = st.checkbox("已檢查需求、核准、採購、驗收及付款覆核的人員分工", key="ch6_evidence3", disabled=st.session_state.get("ch6_submitted", False))

    st.markdown("---")
    st.markdown("## 🧠 第三關：綜合判斷主要控制風險")
    f6answer = st.radio(
        "依照全部案件資料，最適當的綜合判斷是？",
        [
            "A. 採購數量與驗收數量一致，因此整筆付款沒有任何風險",
            "B. 只要財務主管最後覆核，前面由同一人處理所有流程就沒有問題",
            "C. 廠商請款金額高於採購金額，就能直接認定廠商有舞弊",
            "D. 加急費缺乏佐證且前段職務分工不足，應在付款前查證費用並改善覆核控制"
        ], index=None, key="ch6_answer_widget", disabled=st.session_state.get("ch6_submitted", False)
    )

    st.markdown("## 📝 第四關：提出完整處理方案")
    f6solution = st.radio(
        "哪一項處理方案最完整且適當？",
        [
            "A. 直接支付 92,000 元，等年度稽核時再檢查",
            "B. 暫緩有疑義的加急費，取得服務紀錄、費用明細及追加核准後重新審核；同時調整職務分工，必要時增加獨立覆核並留下紀錄",
            "C. 直接刪除加急費及原請款資料，不需通知相關部門",
            "D. 只要求陳員口頭保證交易正確，便可完成付款"
        ], index=None, key="ch6_solution_widget", disabled=st.session_state.get("ch6_submitted", False)
    )

    if not st.session_state.get("ch6_submitted", False):
        if st.button("📨 提交第六章最終調查結果", use_container_width=True):
            if f6answer is None or f6solution is None:
                st.warning("請完成綜合風險判斷及完整處理方案。")
            elif not (f6e1 or f6e2 or f6e3):
                st.warning("請至少完成一項綜合查核標記。")
            else:
                st.session_state.ch6_submitted = True
                st.session_state.ch6_answer = f6answer
                st.session_state.ch6_solution = f6solution
                st.rerun()

    if st.session_state.get("ch6_submitted", False):
        ev6 = round((int(st.session_state.ch6_evidence1) + int(st.session_state.ch6_evidence2) + int(st.session_state.ch6_evidence3)) / 3 * 20)
        ans6 = 40 if st.session_state.ch6_answer.startswith("D.") else 0
        sol6 = 40 if st.session_state.ch6_solution.startswith("B.") else 0
        total6 = ev6 + ans6 + sol6
        st.session_state.chapter_scores[6] = total6
        record_chapter_result(6, total6)
        st.markdown("---")
        st.markdown("## 🏆 第六章最終調查結果")
        st.metric("本章總分", f"{total6} / 100 分")
        st.progress(total6 / 100)
        c6 = st.columns(3)
        c6[0].metric("查核標記", f"{ev6} / 20")
        c6[1].metric("綜合判斷", f"{ans6} / 40")
        c6[2].metric("處理方案", f"{sol6} / 40")
        if ans6:
            st.success("綜合判斷正確！你同時辨識出費用佐證不足與職務分工風險。")
        else:
            st.error("綜合判斷需要修正，請同時考量文件、費用及人員分工。")
        if sol6:
            st.success("處理方案正確！你提出付款前查證及職務分工改善措施。")
        else:
            st.error("處理方案需要修正，應先補足證據並改善控制，不可直接付款。")
        st.info("""
        **本案綜合解析：**
        1. **文件核對：** 採購單與驗收單均為 8 台、80,000 元，兩者相符。
        2. **付款確認：** 請款單另列 12,000 元加急處理費，但沒有合約依據、服務明細或追加核准，不能直接認定該費用合理。
        3. **職務分工：** 陳員同時負責需求提出、核准、採購及驗收，職務過度集中，應適當分離不相容職務。
        4. **例外處理：** 付款尚未執行，應先暫緩有疑義的費用，取得適當證明並完成核准及重新審核。

        **建議控制措施：** 將需求提出、核准、採購、驗收及付款適當分工；對額外費用設定合約、服務證明及追加核准要求；付款前由獨立人員核對文件並保留完整紀錄。若人力有限，應設計主管覆核、定期抽查等補償性控制。
        """)
        if total6 == 100:
            st.success("🌟 恭喜完成六章全部挑戰！你已整合多項內部控制查核觀念。")
        elif total6 >= 60:
            st.info("🌱 你已掌握多數重點，再複習錯誤項目會更完整。")
        else:
            st.warning("📖 請閱讀綜合解析，重新整理各項控制風險與處理程序。")
        if st.button("🔄 重新挑戰第六章", use_container_width=True):
            for k in ["ch6_evidence1", "ch6_evidence2", "ch6_evidence3", "ch6_answer_widget", "ch6_solution_widget", "ch6_answer", "ch6_solution", "ch6_submitted"]:
                st.session_state.pop(k, None)
            st.session_state.pop("chapter_attempt_id_6", None)
            st.session_state.chapter_scores.pop(6, None)
            st.rerun()
        if st.button("🎓 查看六章通關總結", use_container_width=True):
            st.session_state.page = "通關總結"
            st.rerun()

    st.markdown("---")
    if st.button("⬅ 返回遊戲首頁"):
        st.session_state.page = "首頁"
        st.rerun()


elif st.session_state.page == "通關總結":
    st.markdown("## 📊 內控實驗室｜學習歷程")
    st.markdown("### 🏆 六章學習成果與挑戰紀錄")
    st.markdown("以下整理本次遊戲中各章已提交的成績。尚未完成或重新挑戰中的章節會標示為未完成。")

    chapter_names = {
        1: "文件核對", 2: "付款確認", 3: "授權與分工",
        4: "例外與補件", 5: "跨筆交易", 6: "綜合案件"
    }
    submitted_flags = {
        chapter_no: bool(
            st.session_state.learning_data.get("latest", {}).get(str(chapter_no))
        ) or st.session_state.get(state_key, False)
        for chapter_no, state_key in {
            1: "case_submitted", 2: "payment_submitted",
            3: "ctrl3_submitted", 4: "ex4_submitted",
            5: "ch5_submitted", 6: "ch6_submitted"
        }.items()
    }
    # 即時計算第一章成績，其他章節使用提交時保存的分數。
    if submitted_flags[1]:
        ev1 = round((int(st.session_state.get("po001_evidence1", False)) + int(st.session_state.get("po001_evidence2", False)) + int(st.session_state.get("po001_evidence3", False))) / 3 * 20)
        an1 = 40 if st.session_state.get("case_answer") == "D. 發票數量與驗收數量不一致" else 0
        so1 = 40 if st.session_state.get("case_solution") == "C. 先確認差異原因，取得正確文件並重新核對" else 0
        st.session_state.chapter_scores[1] = ev1 + an1 + so1

    rows = []
    completed_scores = []
    for chapter_no, chapter_name in chapter_names.items():
        is_done = submitted_flags[chapter_no]
        score = st.session_state.chapter_scores.get(chapter_no)
        if is_done and score is not None:
            completed_scores.append(score)
            status = "已完成"
            score_text = f"{score} / 100 分"
        else:
            status = "尚未完成"
            score_text = "—"
        rows.append({"章節": f"第{chapter_no}章｜{chapter_name}", "完成狀態": status, "成績": score_text})

    st.table(rows)
    completed_count = len(completed_scores)
    total_points = sum(completed_scores)
    average_score = round(total_points / completed_count, 1) if completed_count else 0
    st.markdown("---")
    m1, m2, m3 = st.columns(3)
    m1.metric("完成章節", f"{completed_count} / 6")
    m2.metric("已完成章節平均", f"{average_score} 分")
    m3.metric("累計得分", f"{total_points} 分")

    # ==========================
    # 第三階段：學習成效分析
    # ==========================
    st.markdown("---")
    st.markdown("## 📈 學習成效分析")
    completion_rate = round(completed_count / 6 * 100, 1)
    a1, a2 = st.columns(2)
    a1.metric("六章完成率", f"{completion_rate}%")
    a2.metric("累積挑戰次數", f"{len(st.session_state.learning_data.get('history', []))} 次")

    # 六章最新成績比較：使用 Streamlit 原生元件，避免 HTML 被解析成程式文字
    st.markdown("### 📊 各章最新成績比較")
    st.caption("依第一章至第六章順序由上而下呈現；尚未提交的章節會保留位置並標示尚未完成。")

    with st.container(border=True):
        for chapter_no, chapter_name in chapter_names.items():
            is_done = submitted_flags[chapter_no]
            score = st.session_state.chapter_scores.get(chapter_no) if is_done else None
            label_col, bar_col, value_col = st.columns([2.2, 6, 1.2], vertical_alignment="center")
            with label_col:
                st.markdown(f"**第{chapter_no}章｜{chapter_name}**")
            with bar_col:
                if score is not None:
                    safe_score = min(max(int(score), 0), 100)
                    st.progress(safe_score / 100)
                else:
                    st.progress(0)
            with value_col:
                if score is not None:
                    st.markdown(f"**{int(score)} / 100**")
                else:
                    st.caption("尚未完成")

    score_rows = [
        {"章節": f"第{i}章｜{chapter_names[i]}", "分數": int(st.session_state.chapter_scores[i])}
        for i in range(1, 7)
        if submitted_flags[i] and st.session_state.chapter_scores.get(i) is not None
    ]
    if score_rows:
        lowest = min(score_rows, key=lambda row: row["分數"])
        weak_rows = [row for row in score_rows if row["分數"] < 70]
        st.markdown("### 🎯 個人化複習建議")
        if weak_rows:
            weak_names = "、".join(row["章節"] for row in weak_rows)
            st.warning(f"以下章節目前低於 70 分，建議優先重新練習：{weak_names}。")
        else:
            st.success("目前已完成章節皆達 70 分以上，請持續透過重新挑戰鞏固觀念。")
        st.info(f"目前已完成章節中，分數最低的是{lowest['章節']}（{lowest['分數']} 分），可優先回顧該章的文件證據、風險辨識與處理決策。")
    else:
        st.info("完成並提交任一章後，這裡就會開始呈現你的成績分析與複習建議。")

    # 比較每章第一次與最近一次挑戰，呈現分數變化
    all_history = st.session_state.learning_data.get("history", [])
    improvement_rows = []
    for chapter_no, chapter_name in chapter_names.items():
        attempts = [item for item in all_history if item.get("chapter") == chapter_no]
        attempts.sort(key=lambda item: item.get("completed_at", ""))
        if len(attempts) >= 2:
            first_score = int(attempts[0].get("score", 0))
            latest_score = int(attempts[-1].get("score", 0))
            change = latest_score - first_score
            improvement_rows.append({
                "章節": f"第{chapter_no}章｜{chapter_name}",
                "第一次": f"{first_score} 分",
                "最近一次": f"{latest_score} 分",
                "分數變化": f"{'+' if change > 0 else ''}{change} 分",
                "表現": "進步" if change > 0 else ("持平" if change == 0 else "下降")
            })
    st.markdown("### 🔄 重複挑戰進步情形")
    if improvement_rows:
        st.dataframe(improvement_rows, use_container_width=True, hide_index=True)
        positive_changes = [int(row["分數變化"].replace(" 分", "").replace("+", "")) for row in improvement_rows]
        average_change = round(sum(positive_changes) / len(positive_changes), 1)
        st.caption(f"有重複挑戰紀錄的章節共 {len(improvement_rows)} 章，第一次至最近一次的平均分數變化為 {average_change:+.1f} 分。")
    else:
        st.caption("目前尚無同一章節的重複挑戰紀錄；重新挑戰後即可比較分數變化。")

    # ==========================
    # 錯誤題目複習：依各章最近一次挑戰的保存快照整理
    # ==========================
    st.markdown("---")
    st.markdown("## 🧠 錯誤題目複習")
    st.caption("以下依各章最近一次提交的答案整理；查核標記未勾選的項目也會列出，方便重新檢查。")

    review_rules = {
        1: {"answer_key": "case_answer", "solution_key": "case_solution", "correct_answer": "D.", "correct_solution": "C.", "evidence": [("po001_evidence1", "採購單"), ("po001_evidence2", "驗收單"), ("po001_evidence3", "廠商發票")]},
        2: {"answer_key": "payment_answer", "solution_key": "payment_solution", "correct_answer": "A.", "correct_solution": "D.", "evidence": [("payment_review1", "付款對象與採購廠商名稱核對"), ("payment_review2", "採購、驗收與請款金額核對"), ("payment_review3", "額外費用合約及核准佐證") ]},
        3: {"answer_key": "ctrl3_answer", "solution_key": "ctrl3_solution", "correct_answer": "C.", "correct_solution": "D.", "evidence": [("ctrl3_evidence1", "採購需求與核准權責"), ("ctrl3_evidence2", "採購與驗收職務分工"), ("ctrl3_evidence3", "付款前獨立覆核")]},
        4: {"answer_key": "ex4_answer", "solution_key": "ex4_solution", "correct_answer": "B.", "correct_solution": "D.", "evidence": [("ex4_evidence1", "原維修申請及核准金額"), ("ex4_evidence2", "額外緊急處理費"), ("ex4_evidence3", "工作紀錄、費用明細及追加核准")]},
        5: {"answer_key": "ch5_answer", "solution_key": "ch5_solution", "correct_answer": "A.", "correct_solution": "C.", "evidence": [("ch5_evidence1", "供應商、發票單號及金額"), ("ch5_evidence2", "付款紀錄與重複付款"), ("ch5_evidence3", "採購單、驗收單及交易筆數")]},
        6: {"answer_key": "ch6_answer", "solution_key": "ch6_solution", "correct_answer": "D.", "correct_solution": "B.", "evidence": [("ch6_evidence1", "採購單、驗收單及請款金額"), ("ch6_evidence2", "加急費明細、合約依據及追加核准"), ("ch6_evidence3", "需求、核准、採購、驗收及付款人員分工")]},
    }
    latest_records = st.session_state.learning_data.get("latest", {})
    review_count = 0
    for chapter_no, chapter_name in chapter_names.items():
        record = latest_records.get(str(chapter_no))
        if not isinstance(record, dict):
            continue
        snapshot = record.get("state", {}) or {}
        rule = review_rules[chapter_no]
        selected_answer = snapshot.get(rule["answer_key"], "") or "尚未作答"
        selected_solution = snapshot.get(rule["solution_key"], "") or "尚未作答"
        missed_evidence = [label for key, label in rule["evidence"] if not snapshot.get(key, False)]
        answer_wrong = not str(selected_answer).startswith(rule["correct_answer"])
        solution_wrong = not str(selected_solution).startswith(rule["correct_solution"])
        if answer_wrong or solution_wrong or missed_evidence:
            review_count += 1
            with st.expander(f"第{chapter_no}章｜{chapter_name}：需要複習", expanded=False):
                if missed_evidence:
                    st.markdown("**未勾選的查核項目**")
                    for label in missed_evidence:
                        st.write(f"- {label}")
                if answer_wrong:
                    st.markdown("**異常判斷**")
                    st.write(f"你的答案：{selected_answer}")
                    st.write(f"正確選項：{rule['correct_answer']}（請回到該章閱讀情境與文件證據）")
                if solution_wrong:
                    st.markdown("**處理方式**")
                    st.write(f"你的答案：{selected_solution}")
                    st.write(f"正確選項：{rule['correct_solution']}（應先查明原因、補齊證據並完成覆核，再決定後續處理）")
                if not answer_wrong and not solution_wrong and not missed_evidence:
                    st.success("本章最近一次挑戰的查核標記與兩題選擇皆正確。")
    if review_count == 0:
        if completed_count:
            st.success("目前已完成章節的最近一次挑戰沒有待複習項目。")
        else:
            st.info("完成並提交章節後，這裡會自動整理需要複習的查核項目與題目。")

    st.markdown("### 🗂️ 學習歷程紀錄")
    history = sorted(
        st.session_state.learning_data.get("history", []),
        key=lambda item: item.get("completed_at", ""),
        reverse=True
    )
    if history:
        history_rows = [
            {
                "完成時間": item.get("completed_at", ""),
                "挑戰章節": f"第{item.get('chapter', '?')}章｜{item.get('chapter_title', '')}",
                "成績": f"{item.get('score', 0)} / 100 分"
            }
            for item in history
        ]
        st.dataframe(history_rows, use_container_width=True, hide_index=True)
    else:
        st.caption("目前尚無已提交的挑戰紀錄。")

    if completed_count == 6:
        st.success("🌟 六章全部完成！你已經走過文件核對、付款確認、職務分工、例外處理、跨筆交易及綜合查核。")
        st.info("學習建議：回顧分數較低的章節，重新練習查核證據、風險判斷與處理決策，將內控觀念應用到實際情境。")
    else:
        st.warning(f"目前完成 {completed_count} 章。尚未完成的章節可以從下方選擇繼續挑戰。")

    st.markdown("### 📚 繼續學習")
    next_pages = [(i, chapter_names[i], page) for i, page in [(1,"案件調查"),(2,"付款確認"),(3,"授權與分工"),(4,"例外與補件"),(5,"跨筆交易"),(6,"綜合案件")] if not submitted_flags[i]]
    if next_pages:
        for chapter_no, chapter_name, page_name in next_pages:
            if st.button(f"前往第{chapter_no}章：{chapter_name}", key=f"summary_go_{chapter_no}", use_container_width=True):
                st.session_state.page = page_name
                st.rerun()
    if st.button("🏠 返回遊戲首頁", use_container_width=True):
        st.session_state.page = "首頁"
        st.rerun()


elif st.session_state.page == "案件調查":
    st.markdown("## 📁 案件調查")
    st.markdown("### 📋 第一章：文件核對")
    
    st.markdown("""
    <div class="paper-card">
        <h2>🔍 案件編號：PO-001</h2>
        <h3>辦公設備採購案件</h3>
        <p>公司收到一筆辦公設備採購付款申請。
        請你檢查相關文件，確認交易是否正確。</p>
        <p>📌 任務：核對採購數量、驗收數量及發票金額。</p>
        <p>📌 身分：新進內部控制查核人員</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## 📂 第一關：閱讀交易文件")
    st.caption("請仔細閱讀以下三份文件，尋找彼此不一致的資訊。")

    tab1, tab2, tab3 = st.tabs([
        "📄 採購單",
        "📦 驗收單",
        "🧾 廠商發票"
    ])

    with tab1:
        st.markdown("### 📄 採購單 PO-001")
        st.write("採購廠商：大成辦公設備有限公司")
        st.write("採購品項：辦公椅")
        st.write("採購數量：10 張")
        st.write("單價：新臺幣 2,500 元")
        st.write("採購總額：新臺幣 25,000 元")
        st.success("採購單已核准")

    with tab2:
        st.markdown("### 📦 驗收單 GR-001")
        st.write("驗收品項：辦公椅")
        st.write("實際驗收數量：10 張")
        st.write("驗收日期：2026 年 12 月 10 日")
        st.success("驗收人員已簽名")

    with tab3:
        st.markdown("### 🧾 廠商發票 INV-001")
        st.write("開立廠商：大成辦公設備有限公司")
        st.write("發票品項：辦公椅")
        st.write("發票數量：12 張")
        st.write("單價：新臺幣 2,500 元")
        st.write("發票總額：新臺幣 30,000 元")
        st.warning("請特別留意發票數量與金額！")

    st.markdown("---")
    st.markdown("## 🔎 第二關：標記查核證據")

    st.write("請勾選你已經檢查過的文件：")

    evidence1 = st.checkbox("已檢查採購單", key="po001_evidence1", disabled=st.session_state.case_submitted)
    evidence2 = st.checkbox("已檢查驗收單", key="po001_evidence2", disabled=st.session_state.case_submitted)
    evidence3 = st.checkbox("已檢查廠商發票", key="po001_evidence3", disabled=st.session_state.case_submitted)

    st.markdown("---")
    st.markdown("## 🧠 第三關：判斷交易是否異常")

    answer = st.radio(
        "根據三份文件，你認為這筆交易的情況是？",
        [
            "A. 文件完全一致，沒有異常",
            "B. 採購單沒有經過核准",
            "C. 廠商名稱不一致",
            "D. 發票數量與驗收數量不一致"
        ],
        index=None,
        key="case_answer_widget",
        disabled=st.session_state.case_submitted
    )

    st.markdown("## 📝 第四關：提出處理方式")

    solution = st.radio(
        "如果發現異常，你認為應該如何處理？",
        [
            "A. 直接依照發票金額付款",
            "B. 忽略數量差異，繼續付款",
            "C. 先確認差異原因，取得正確文件並重新核對",
            "D. 直接刪除驗收紀錄"
        ],
        index=None,
        key="case_solution_widget",
        disabled=st.session_state.case_submitted
    )

    if not st.session_state.case_submitted:
      if st.button("📨 提交查核結果", use_container_width=True):

        if not (evidence1 or evidence2 or evidence3):
            st.warning("請至少完成一份文件的查閱與證據標記。")

        elif answer is None or solution is None:
            st.warning("請完成異常判斷及處理方式。")

        else:
            st.session_state.case_submitted = True
            st.session_state.case_answer = answer
            st.session_state.case_solution = solution

    if st.session_state.get("case_submitted", False):

        st.markdown("---")
        st.markdown("## 📊 查核結果")

        if st.session_state.case_answer == \
                "D. 發票數量與驗收數量不一致":
            st.success("異常判斷正確！你成功發現文件差異。")
        else:
            st.error("這次判斷不正確，請參考下方教材解析。")

        if st.session_state.case_solution == \
                "C. 先確認差異原因，取得正確文件並重新核對":
            st.success("處理方式正確！")
        else:
            st.error("處理方式需要修正。")

        # 異常判斷錯誤解析
        if st.session_state.case_answer != \
                "D. 發票數量與驗收數量不一致":

            st.info("""
            ### 📖 異常判斷解析

            **正確答案：B. 發票數量與驗收數量不一致**

            本案件中：

            - 採購單：10 張
            - 驗收單：10 張
            - 廠商發票：12 張

            發票數量比實際驗收數量多出 2 張，
            因此存在文件不一致的異常。

            **內部控制風險：**

            如果未確認差異就付款，
            可能造成公司支付不應支付的款項。
            """)

        # 處理方式錯誤解析
        if st.session_state.case_solution != \
                "C. 先確認差異原因，取得正確文件並重新核對":

            st.info("""
            ### 📖 處理方式解析

            **正確答案：B. 先確認差異原因，取得正確文件並重新核對**

            發現文件數量不一致時，應：

            1. 暫停付款程序。
            2. 聯絡採購及驗收相關人員。
            3. 確認發票數量與實際驗收數量的差異。
            4. 取得正確文件後重新核對。

            **內部控制重點：**

            付款前必須確認採購、驗收及發票資料一致，
            避免錯誤付款。
            """)
        
        # =========================
        # 調查員自動計分系統
        # =========================

        # 文件查核：每完成一份文件給予部分分數
        evidence_score = round(
        (int(evidence1) + int(evidence2) + int(evidence3))
        / 3 * 20
        )

        evidence_score = round(evidence_score)


        
        answer_score = 40 if (
            st.session_state.case_answer
            == "D. 發票數量與驗收數量不一致"
        ) else 0

        solution_score = 40 if (
            st.session_state.case_solution
            == "C. 先確認差異原因，取得正確文件並重新核對"
        ) else 0

        total_score = (
            evidence_score
            + answer_score
            + solution_score
        )

        st.session_state.total_score = total_score
        st.session_state.evidence_score = evidence_score
        st.session_state.answer_score = answer_score
        st.session_state.solution_score = solution_score
        st.session_state.chapter_scores[1] = total_score
        record_chapter_result(1, total_score)

        st.markdown("---")
        st.markdown("## 🏆 調查員本次成績")

        st.metric(
            "本次總分",
            f"{total_score} / 100 分"
        )


     

        # 成績進度條
        st.markdown("""
        <style>
        div[data-testid="stProgress"] > div {
            background-color: #E5E8DC !important;
        }

        div[data-testid="stProgress"] > div > div {
            background-color: #78977D !important;
        }
        </style>
        """, unsafe_allow_html=True)

        total_score = st.session_state.get("total_score", 0)
        progress_value = min(max(total_score, 0), 100)

        st.markdown(f"""
        <div style="
            width: 100%;
            height: 13px;
            background-color: #E5E8DC;
            border-radius: 20px;
            overflow: hidden;
        ">
            <div style="
                width: {progress_value}%;
                height: 100%;
                background-color: #78977D;
                border-radius: 20px;
                transition: width 0.5s ease;
            "></div>
        </div>
        """, unsafe_allow_html=True)

        st.caption(
            f"本次調查得分：{st.session_state.get('total_score', 0)} / 100"
        )


        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "文件查核",
                f"{st.session_state.get('evidence_score', 0)} / 20"
            )

        with col2:
            st.metric(
                "異常判斷",
                f"{st.session_state.get('answer_score', 0)} / 40"
            )

        with col3:
            st.metric(
                "處理方式",
                f"{st.session_state.get('solution_score', 0)} / 40"
            )

        if total_score == 100:
                    st.success("🌟 太棒了！你已經掌握本次內控調查重點！")
        elif total_score >= 60:
                    st.info("🌱 做得不錯！再複習一下錯誤的部分。")
        else:
                    st.warning("📖 別灰心！閱讀下方解析，再挑戰一次。")


        st.markdown("### 📚 內部控制知識解析")

        st.info("""
                **本案件的異常：**

                採購單核准數量為 10 張，驗收數量為 10 張，
                但廠商發票卻列出 12 張。

                因此，發票數量比實際驗收數量多出 2 張，
                形成 5,000 元的金額差異。

                **涉及的內部控制：**

                1. 採購文件與付款文件核對。
                2. 驗收紀錄的完整性。
                3. 付款前的文件審核。

                **正確處理方式：**

                暫緩有疑慮的付款，向相關人員確認差異原因，
                取得正確文件後再進行核對與審核。
                """)

        st.markdown("### 🏅 本關學習重點")
        st.write("""
                - 能夠比對採購單、驗收單及發票。
                - 能夠發現數量與金額差異。
                - 能夠理解付款前文件核對的重要性。
                """)

        st.button("🔄 重新挑戰本案件", on_click=reset_case_state)
        if st.button("➡️ 前往第二章：付款確認", use_container_width=True):
            st.session_state.page = "付款確認"
            st.rerun()

        st.markdown("---")

        if st.button("⬅ 返回遊戲首頁"):
                st.session_state.page = "首頁"
                st.rerun()
