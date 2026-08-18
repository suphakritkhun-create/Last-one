import streamlit as st
import math

st.set_page_config(page_title="Baccarat AI V7 - Ensemble Master", layout="wide", initial_sidebar_state="collapsed")

# --- CSS V7 (UI ล้ำสมัย จัดเต็ม) ---
st.markdown('''
<style>
    .main { background-color: #0b0f19; color: #e6edf3; font-family: sans-serif; }
    .stButton>button { border-radius: 8px; font-weight: 800; height: 50px; font-size: 16px; border: none; transition: 0.2s; }
    .btn-b { background-color: #da3633 !important; color: white !important; }
    .btn-p { background-color: #238636 !important; color: white !important; }
    .dashboard { display: flex; gap: 10px; margin-bottom: 20px; flex-wrap: wrap; }
    .stat-box { flex: 1; min-width: 120px; text-align: center; background: #161b22; padding: 15px; border-radius: 12px; border: 1px solid #30363d; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }
    .stat-box h3 { margin: 5px 0 0 0; font-size: 24px; font-weight: 900; }
    .stat-box p { margin: 0; font-size: 11px; color: #8b949e; letter-spacing: 0.5px; }
    .signal-card { background: linear-gradient(145deg, #161b22, #0d1117); padding: 20px; border-radius: 12px; border: 1px solid #30363d; border-left: 8px solid; margin-bottom: 15px; }
    .bead-plate { display: grid; grid-template-rows: repeat(6, 40px); grid-auto-flow: column; grid-auto-columns: 40px; gap: 4px; padding: 15px; background: #161b22; border-radius: 12px; overflow-x: auto; border: 1px solid #30363d; min-height: 280px; }
    .bead { width: 38px; height: 38px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 15px; color: white; box-shadow: 0 2px 4px rgba(0,0,0,0.5); }
    .bead.B { background: #d73a49; border: 2px solid #b31d28; }
    .bead.P { background: #0366d6; border: 2px solid #005cc5; }
    .bead.T { background: #28a745; border: 2px solid #22863a; }
    .badge { display: inline-block; padding: 4px 10px; border-radius: 20px; font-size: 12px; font-weight: bold; margin-right: 5px; margin-bottom: 5px; }
</style>
''', unsafe_allow_html=True)

# --- State Management ---
if 'history' not in st.session_state: st.session_state.history = []

def get_big_road(hist):
    filtered = [r for r in hist if r in ['B', 'P']]
    if not filtered: return []
    road, curr, count = [], filtered[0], 1
    for r in filtered[1:]:
        if r == curr: count += 1
        else:
            road.append({'color': curr, 'length': count})
            curr, count = r, 1
    road.append({'color': curr, 'length': count})
    return road

# --- V7: All-in-One Ensemble AI (ห้ามหยุด ทายทุกไม้) ---
def predict_next(hist):
    if not hist: return 'B', 55.0, "🎲 ไม้แรกสุด (เปิดเกม): ระบบแนะนำให้ลง Banker อิงตามค่า House Edge สากล", ["เปิดเกม", "Banker Edge"]
    
    filtered = [r for r in hist if r in ['B', 'P']]
    if not filtered: return 'B', 55.0, "🎲 รอไพ่ แดง/น้ำเงิน ใบแรก (แนะนำ Banker)", ["เปิดเกม"]

    big_road = get_big_road(filtered)
    last_color = filtered[-1]
    opp_color = 'B' if last_color == 'P' else 'P'

    # ระบบเก็บคะแนน (Scoring System)
    score_B, score_P = 0, 0
    reasons, tags = [], []

    curr_len = big_road[-1]['length']

    # 1. สูตรน้ำเงินไหลเชี่ยว / มังกร / ทะลุกราฟชนขอบ (จากคลิป V.3 ล่าสุด)
    if curr_len >= 3:
        pts = 30 + (curr_len * 5)
        if last_color == 'B': score_B += pts
        else: score_P += pts
        reasons.append(f"🐉 ไหลตามน้ำ (มังกรยาว {curr_len})")
        tags.append("มังกรไหล")
        if curr_len >= 5: tags.append("ทะลุกราฟ (ชนขอบ)")

    # 2. สูตร 3 ตัด 1 (จากคลิป V.3 ล่าสุด)
    if curr_len == 3 and len(big_road) >= 2 and big_road[-2]['length'] >= 3:
        if opp_color == 'B': score_B += 25
        else: score_P += 25
        reasons.append("✂️ ทรงไพ่ 3 ตัด 1 ดักสวนได้เลย")
        tags.append("3 ตัด 1")

    # 3. สูตร 2 ตัวตัด (V1-V2)
    if curr_len == 2 and len(big_road) >= 2 and big_road[-2]['length'] == 2:
        if opp_color == 'B': score_B += 20
        else: score_P += 20
        reasons.append("✂️ ทรงไพ่ 2 ตัวตัดชัดเจน")
        tags.append("2 ตัวตัด")

    # 4. สูตรปิงปอง (V1-V2)
    if len(big_road) >= 3 and big_road[-1]['length']==1 and big_road[-2]['length']==1 and big_road[-3]['length']==1:
        if opp_color == 'B': score_B += 35
        else: score_P += 35
        reasons.append("🏓 กราฟเข้าทรงปิงปอง (สลับสี)")
        tags.append("ปิงปอง")

    # 5. สูตรยุทธหัตถี ช่องที่ 5 (V6)
    if len(big_road) >= 5 and len(big_road) % 5 == 0 and curr_len == 1:
        if opp_color == 'B': score_B += 40
        else: score_P += 40
        reasons.append("🐘 เข้าสูตรยุทธหัตถีช่อง 5 (แทงสวนสีช่อง 5 ทันที)")
        tags.append("ยุทธหัตถีช่อง 5")

    # 6. สูตร 3 เกลอ สีล้วน (V6)
    if len(big_road) >= 4:
        k1 = 'B' if big_road[-1]['length'] == big_road[-2]['length'] else 'P'
        k2 = 'B' if big_road[-1]['length'] == big_road[-3]['length'] else 'P'
        k3 = 'B' if big_road[-1]['length'] == big_road[-4]['length'] else 'P'
        kler = [k1, k2, k3]
        if kler.count('B') == 3:
            score_B += 30; reasons.append("📊 3 เกลอชี้นำไปที่ แดง ล้วน"); tags.append("3เกลอสีล้วน")
        elif kler.count('P') == 3:
            score_P += 30; reasons.append("📊 3 เกลอชี้นำไปที่ น้ำเงิน ล้วน"); tags.append("3เกลอสีล้วน")

    # 7. สูตร Markov Chain / สถิติความน่าจะเป็นรวม (V4-V5)
    # **ใช้เป็นตัวรับจบ เพื่อไม่ให้ AI หยุดแทงแม้แต่ไม้เดียว**
    transitions = {'B': {'B': 0, 'P': 0}, 'P': {'B': 0, 'P': 0}}
    for i in range(len(filtered) - 1): transitions[filtered[i]][filtered[i + 1]] += 1
    total_trans = transitions[last_color]['B'] + transitions[last_color]['P']
    if total_trans > 0:
        prob_stay = transitions[last_color][last_color] / total_trans
        if prob_stay >= 0.5:
            if last_color == 'B': score_B += (prob_stay * 50)
            else: score_P += (prob_stay * 50)
            reasons.append(f"⚙️ สถิติ Markov ชี้ให้ตามสีเดิม ({prob_stay*100:.0f}%)")
        else:
            if opp_color == 'B': score_B += ((1-prob_stay) * 50)
            else: score_P += ((1-prob_stay) * 50)
            reasons.append(f"⚙️ สถิติ Markov ชี้ให้ดักตัดสี ({(1-prob_stay)*100:.0f}%)")
    
    # รวมคะแนนตัดสิน
    score_B += 1 # Base Bias
    if score_B > score_P:
        target, diff, total = 'B', score_B - score_P, score_B + score_P
    else:
        target, diff, total = 'P', score_P - score_B, score_B + score_P

    conf = 50 + (diff / total) * 45  # สเกลเป็น 50% - 95%
    conf = min(99.0, max(51.0, conf))

    if not tags: tags.append("วิเคราะห์สถิติรวม (ดักทาง)")
    logic_desc = " + ".join(reasons)
    
    return target, conf, logic_desc, tags

# --- ระบบคำนวณเงินทุน Real-Time ตลอดทั้งกระดาน ---
def simulate_balance(hist, capital, base_bet, strategy):
    balance = capital
    wins, losses, current_streak = 0, 0, 0
    next_bet = base_bet

    for i in range(len(hist)):
        target, _, _, _ = predict_next(hist[:i]) # ทายโดยใช้ข้อมูล "ก่อนหน้า" ตานี้
        actual = hist[i]

        # คำนวณยอดแทงในตานี้
        bet = base_bet * (2 ** current_streak) if strategy == "Martingale (ทบเวลาเสีย)" else base_bet

        if actual == 'T': continue # เสมอ ไม่หักเงิน ไม่นับ Streak

        if target == actual: # ทายถูก
            wins += 1
            payout = bet * 0.95 if target == 'B' else bet
            balance += payout
            current_streak = 0 # รีเซ็ตไม้
        else: # ทายผิด
            losses += 1
            balance -= bet
            current_streak += 1 # นับไม้ทบ

    # คำนวณยอดแทง "สำหรับไม้ต่อไป"
    next_bet = base_bet * (2 ** current_streak) if strategy == "Martingale (ทบเวลาเสีย)" else base_bet
    return balance, wins, losses, current_streak, next_bet


# --- UI หน้าเว็บ ---
st.markdown("<h2 style='text-align:center; color: #ffca28; margin-bottom: 5px;'>🤖 Baccarat AI V7 : Ensemble Master</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color: #8b949e; margin-top: 0;'>รวมทุกสูตร AI • ทายทุกไม้ไม่มีหยุด • คำนวณทุนเรียลไทม์</p>", unsafe_allow_html=True)

with st.expander("⚙️ ตั้งค่าเงินทุน & กลยุทธ์ (แก้ไขได้ตลอด)", expanded=True):
    col_m1, col_m2, col_m3 = st.columns(3)
    with col_m1: capital = st.number_input("ทุนเริ่มต้น (บาท)", min_value=100, value=3000, step=100)
    with col_m2: base_bet = st.number_input("แทงไม้ละ (บาท)", min_value=10, value=100, step=50)
    with col_m3: strategy = st.selectbox("การเดินเงิน", ["Martingale (ทบเวลาเสีย)", "Flat (แทงเท่าเดิมตลอด)"])

history = st.session_state.history

# ทำการจำลองเงินทุนจากอดีตจนถึงปัจจุบัน
current_balance, wins, losses, current_streak, next_bet_amount = simulate_balance(history, capital, base_bet, strategy)
profit = current_balance - capital
win_rate = (wins / (wins + losses) * 100) if (wins + losses) > 0 else 0

profit_color = "#3fb950" if profit >= 0 else "#da3633"

# Dashboard อัปเดตเงินจริง
dashboard_html = f"""
<div class="dashboard">
    <div class="stat-box">
        <p>TOTAL ROUNDS (เล่นไปแล้ว)</p>
        <h3>{len([r for r in history if r in ['B', 'P']])} <span style="font-size:14px; color:#8b949e;">ตา</span></h3>
    </div>
    <div class="stat-box">
        <p>CURRENT BALANCE (ทุนคงเหลือ)</p>
        <h3 style="color:{profit_color};">{current_balance:,.2f} ฿</h3>
    </div>
    <div class="stat-box">
        <p>PROFIT / LOSS (กำไร/ขาดทุน)</p>
        <h3 style="color:{profit_color};">{'+' if profit >= 0 else ''}{profit:,.2f} ฿</h3>
    </div>
    <div class="stat-box">
        <p>AI WIN RATE (อัตราชนะ)</p>
        <h3 style="color:#58a6ff;">{win_rate:.1f}%</h3>
    </div>
</div>
"""
st.markdown(dashboard_html, unsafe_allow_html=True)

# ปุ่มกด
b_col, p_col, t_col = st.columns(3)
if b_col.button("🔴 BANKER", use_container_width=True): st.session_state.history.append('B'); st.rerun()
if p_col.button("🔵 PLAYER", use_container_width=True): st.session_state.history.append('P'); st.rerun()
if t_col.button("🟢 TIE", use_container_width=True): st.session_state.history.append('T'); st.rerun()

st.write("")
u_col, c_col = st.columns(2)
if u_col.button("↩️ ลบตาล่าสุด", use_container_width=True): 
    if history: st.session_state.history.pop(); st.rerun()
if c_col.button("🗑️ ล้างกระดาน (เริ่มห้องใหม่)", use_container_width=True): 
    st.session_state.history = []; st.rerun()

# ตาราง
if history:
    beads = "".join([f"<div class='bead {res}'>{res}</div>" for res in history])
    st.markdown(f"<div class='bead-plate'>{beads}</div>", unsafe_allow_html=True)
else:
    st.markdown("<div class='bead-plate' style='display:flex; justify-content:center; align-items:center; color:#8b949e;'>รอการป้อนข้อมูลไม้แรก...</div>", unsafe_allow_html=True)

# ฟันธงไม้ต่อไป (ไม่มีพัก ไม่มีรอ)
target, prob, logic_desc, tags = predict_next(history)

st.markdown("<h4 style='color: #8b949e; border-bottom: 1px solid #30363d; padding-bottom: 10px; margin-top:20px;'>⚡ AI TARGET SIGNAL (ไม้ต่อไป)</h4>", unsafe_allow_html=True)

color_hex = "#da3633" if target == 'B' else "#238636"
target_name = "🔴 BANKER" if target == 'B' else "🔵 PLAYER"
tag_html = "".join([f"<span class='badge' style='background-color:{color_hex}30; color:{color_hex}; border: 1px solid {color_hex};'>{t}</span>" for t in tags])

wood_level = current_streak + 1

st.markdown(f'''
<div class="signal-card" style="border-left-color: {color_hex};">
    <div style="display:flex; justify-content:space-between; align-items:flex-start;">
        <div style="flex: 2;">
            <div>{tag_html}</div>
            <h2 style="margin:10px 0 0 0; color:{color_hex}; font-size: 38px;">{target_name}</h2>
            <p style="margin:5px 0 15px 0; font-size:14px; color:#c9d1d9; line-height: 1.5;">{logic_desc}</p>
            <div style="background: #1e242d; padding: 12px 18px; border-radius: 8px; display: inline-block; border: 1px solid #ffca28;">
                <span style="color:#8b949e; font-size: 14px;">สถานะการเดินเงิน: ไม้ที่ <b>{wood_level}</b> ➔ แทงตาถัดไป: </span>
                <span style="color:#ffca28; font-weight:bold; font-size: 22px;">{next_bet_amount:,.0f} ฿</span>
            </div>
        </div>
        <div style="text-align:right; flex: 1;">
            <p style="margin:0; font-size:12px; color:#8b949e;">CONFIDENCE</p>
            <h1 style="margin:0; color:#3fb950; font-size: 42px;">{prob:.1f}%</h1>
        </div>
    </div>
    <div style="width:100%; background:#0d1117; height:8px; border-radius:4px; margin-top:25px; box-shadow: inset 0 1px 3px rgba(0,0,0,0.5);">
        <div style="width:{prob}%; background:{color_hex}; height:100%; border-radius:4px; transition: width 0.5s;"></div>
    </div>
</div>
''', unsafe_allow_html=True)
