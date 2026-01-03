import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# --- 頁面全域設定 ---
st.set_page_config(page_title="建築全流程系統 V7 (完全版)", layout="wide", initial_sidebar_state="expanded")

st.title("🏢 建築全流程系統 V7.0 (完全客製化版)")
st.markdown("##### 包含：V1(人數) + V5(氣候建材+單價) + V2(平面) + V3(結構) + V4(結構單價+總表)")
st.markdown("---")

# ==========================================
# 側邊欄：全域核心參數
# ==========================================
with st.sidebar:
    st.header("🎛️ 核心參數控制")
    
    st.subheader("1. 基地經緯度")
    lat = st.number_input("緯度 (Latitude)", value=25.03, step=0.1)
    lon = st.number_input("經度 (Longitude)", value=121.56, step=0.01)
    
    st.subheader("2. 基地尺寸")
    land_width = st.number_input("基地面寬 (m)", value=12.0, step=0.5)
    land_depth = st.number_input("基地深度 (m)", value=20.0, step=0.5)
    land_area = land_width * land_depth
    
    st.subheader("3. 樓層與結構")
    floors = st.number_input("總樓層數", value=7, min_value=1)
    span_x = st.slider("X向柱距 (m)", 3.0, 12.0, 6.0)
    span_y = st.slider("Y向柱距 (m)", 3.0, 12.0, 5.0)

# --- 核心邏輯 ---
def get_climate_zone(latitude):
    abs_lat = abs(latitude)
    if abs_lat < 23.5:
        return "熱帶 (Tropical)", "🔥 高溫多濕", "遮陽、隔熱、通風"
    elif abs_lat < 40:
        return "溫帶 (Subtropical)", "🌤️ 四季分明", "適度保溫、季節性遮陽"
    else:
        return "寒帶 (Cold)", "❄️ 寒冷乾燥", "高度氣密、加強保溫、吸熱"

climate_zone, climate_desc, strategy = get_climate_zone(lat)

# --- 分頁導航 ---
tab1, tab2, tab3, tab4 = st.tabs([
    "1️⃣ 需求與建材 (含單價)", 
    "2️⃣ 平面配置", 
    "3️⃣ 結構安全", 
    "4️⃣ 結構估價 (含單價)"
])

# ==========================================
# Tab 1: 需求與建材 (V1+V5 整合 + 單價輸入)
# ==========================================
with tab1:
    c1_left, c1_right = st.columns([1, 1.5])
    
    # --- 左側：輸入與選擇 ---
    with c1_left:
        st.subheader("👥 使用者設定")
        count_adult = st.number_input("一般成人", 0, 500, 10)
        count_elder = st.number_input("高齡長者", 0, 100, 2)
        count_disabled = st.number_input("身障人士", 0, 50, 0)
        count_child = st.number_input("幼童", 0, 100, 0)
        
        st.markdown("---")
        st.subheader("🧱 建材選用與單價")
        st.info(f"氣候帶：{climate_zone}")
        
        # 1. 玻璃選擇與單價
        glass_opts = {
            "一般單層玻璃": 1500,
            "雙層中空玻璃": 3000,
            "Low-E 節能玻璃": 4500,
            "三層氣密玻璃": 6500
        }
        # 智慧預設
        def_idx = 2 if abs(lat)<23.5 else (3 if abs(lat)>40 else 1)
        sel_glass_name = st.selectbox("開窗玻璃系統", list(glass_opts.keys()), index=def_idx)
        # 【重要】這裡讓使用者可以改單價
        default_glass_price = glass_opts[sel_glass_name]
        user_glass_price = st.number_input("玻璃單價 ($/m²)", value=default_glass_price, step=100, help="可手動修改預算單價")
        
        # 2. 外牆選擇與單價
        wall_opts = {
            "一般塗料": 1000,
            "隔熱塗料": 1800,
            "金屬包板": 6500,
            "乾掛石材(含保溫)": 8500
        }
        sel_wall_name = st.selectbox("外牆裝修材質", list(wall_opts.keys()), index=1)
        # 【重要】這裡讓使用者可以改單價
        default_wall_price = wall_opts[sel_wall_name]
        user_wall_price = st.number_input("外牆單價 ($/m²)", value=default_wall_price, step=100, help="可手動修改預算單價")

    # --- 右側：地圖與結果 ---
    with c1_right:
        st.subheader("🗺️ 基地位置")
        st.map(pd.DataFrame({'lat': [lat], 'lon': [lon]}), zoom=14)
        
        st.subheader("📋 設計規範檢核")
        reqs = []
        if count_elder > 0 or count_disabled > 0:
            reqs.append("✅ **無障礙**：坡道(1:12)、扶手、寬敞走道")
        if count_child > 0:
            reqs.append("✅ **幼童防護**：防墜欄杆間隙 < 10cm")
        reqs.append(f"✅ **氣候對策**：{strategy}")
        
        for r in reqs:
            st.write(r)
            
        # 計算外牆預算 (傳遞給 Tab 4)
        perimeter = (land_width + land_depth) * 2
        area_facade = perimeter * 3.2 * floors * 0.7 
        area_window = perimeter * 3.2 * floors * 0.3 
        
        cost_facade_total = (area_facade * user_wall_price) + (area_window * user_glass_price)
        
        st.write("---")
        st.write("#### 外牆預算預估")
        st.caption(f"外牆面積: {area_facade:.0f} m² | 開窗面積: {area_window:.0f} m²")
        st.metric("外觀工程總價 (Tab 1)", f"$ {cost_facade_total:,.0f}")

# ==========================================
# Tab 2: 平面配置 (V2)
# ==========================================
with tab2:
    st.subheader("📐 結構平面配置")
    c2_1, c2_2 = st.columns([3, 1])
    with c2_1:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.add_patch(patches.Rectangle((0,0), land_width, land_depth, fill=False, edgecolor='red', linestyle='--'))
        nx = int(land_width // span_x) + 1
        ny = int(land_depth // span_y) + 1
        if (nx-1)*span_x < land_width*0.8: nx += 1
        if (ny-1)*span_y < land_depth*0.8: ny += 1
        xs, ys = np.linspace(0, land_width-0.6, nx), np.linspace(0, land_depth-0.6, ny)
        total_cols = 0
        for x in xs:
            for y in ys:
                ax.add_patch(patches.Rectangle((x, y), 0.6, 0.6, facecolor='#555'))
                total_cols += 1
                if x > 0: ax.plot([x-span_x+0.6, x], [y+0.3, y+0.3], 'b-', alpha=0.3)
                if y > 0: ax.plot([x+0.3, x+0.3], [y-span_y+0.6, y], 'b-', alpha=0.3)
        ax.set_xlim(-2, land_width+2); ax.set_ylim(-2, land_depth+2); ax.set_aspect('equal')
        st.pyplot(fig)
    with c2_2:
        st.metric("總柱數", total_cols)
        st.metric("實際X跨距", f"{land_width/(nx-1):.2f}m")

# ==========================================
# Tab 3: 結構安全 (V3)
# ==========================================
with tab3:
    st.subheader("🛡️ 結構載重與安全檢核")
    c3_1, c3_2 = st.columns(2)
    with c3_1:
        fc = st.selectbox("混凝土強度 f'c", [210, 280, 350, 420], index=1)
        col_w = st.slider("柱寬 (cm)", 50, 120, 60, step=10)
        col_d = st.slider("柱深 (cm)", 50, 120, 60, step=10)
        
        trib_area = (land_width/(nx-1)) * (land_depth/(ny-1))
        total_load = (trib_area * 900 * floors) / 1000.0
        capacity = (0.65 * 0.85 * fc * col_w * col_d) / 1000.0
        ratio = total_load / capacity
        is_safe = ratio < 1.0
        
        if is_safe: st.success(f"✅ 安全 (D/C: {ratio:.2f})")
        else: st.error(f"❌ 危險 (D/C: {ratio:.2f}) - 請加大柱子")

    with c3_2:
        fig2, ax2 = plt.subplots(figsize=(6, 4))
        ax2.add_patch(patches.Rectangle((0,0), land_width, land_depth, fill=False, edgecolor='#aaa'))
        cx, cy = xs[len(xs)//2], ys[len(ys)//2]
        for x in xs:
            for y in ys:
                color = ('red' if not is_safe else 'green') if (x==cx and y==cy) else 'green'
                ax2.add_patch(patches.Rectangle((x, y), col_w/100, col_d/100, facecolor=color))
        ax2.set_xlim(-1, land_width+1); ax2.set_ylim(-1, land_depth+1); ax2.set_aspect('equal'); ax2.axis('off')
        st.pyplot(fig2)

# ==========================================
# Tab 4: 結構估價 (V4 + 單價輸入)
# ==========================================
with tab4:
    st.subheader("💰 專案總體估價單")
    
    if not is_safe:
        st.error("⚠️ 結構未通過，請先回 Tab 3 修正結構設計。")
    else:
        c4_left, c4_right = st.columns(2)
        
        with c4_left:
            st.write("#### 1. 結構單價設定")
            # 【重要】這裡恢復了 V4 的單價輸入欄
            price_conc = st.number_input("混凝土單價 ($/m³)", value=2500, step=100)
            price_rebar = st.number_input("鋼筋單價 (連工帶料) ($/ton)", value=28000, step=500)
            
            st.write("#### 2. 配筋設計")
            rebar_size = st.selectbox("主筋號數", ["#6", "#7", "#8", "#10"], index=2)
            
            # 配筋計算與繪圖
            bar_area = {"#6":2.87, "#7":3.87, "#8":5.07, "#10":7.94}[rebar_size]
            n_bars = int(np.ceil(col_w*col_d*0.01/bar_area))
            if n_bars<4: n_bars=4
            
            fig3, ax3 = plt.subplots(figsize=(3,3))
            ax3.add_patch(patches.Rectangle((0,0), col_w, col_d, facecolor='#ddd', edgecolor='black'))
            ax3.text(col_w/2, col_d/2, f"{n_bars}-{rebar_size}", ha='center', color='red', fontsize=15, fontweight='bold')
            ax3.set_xlim(-5, col_w+5); ax3.set_ylim(-5, col_d+5); ax3.axis('off')
            st.pyplot(fig3)

        with c4_right:
            st.write("#### 3. 費用總表")
            
            # 算量
            vol_struct = (land_area*floors*0.25) + (col_w*col_d/10000 * 3.2 * total_cols * floors)
            weight_steel = vol_struct * 0.18 # ton
            
            # 計價
            cost_struct_conc = vol_struct * price_conc
            cost_struct_steel = weight_steel * price_rebar
            cost_structure_total = cost_struct_conc + cost_struct_steel
            
            grand_total = cost_structure_total + cost_facade_total
            
            # 建立詳細報表
            df_cost = pd.DataFrame({
                "分項": ["混凝土工程", "鋼筋工程", "外牆與門窗 (Tab 1)", "總計"],
                "單價參考": [f"${price_conc}/m³", f"${price_rebar}/t", "詳Tab1設定", "-"],
                "數量": [f"{vol_struct:.1f} m³", f"{weight_steel:.1f} t", "-", "-"],
                "金額": [
                    f"${cost_struct_conc:,.0f}", 
                    f"${cost_struct_steel:,.0f}", 
                    f"${cost_facade_total:,.0f}", 
                    f"${grand_total:,.0f}"
                ]
            })
            st.table(df_cost)
            
            st.success(f"🏆 全案總造價： NT$ {grand_total/10000:,.1f} 萬")
            st.metric("單坪造價估算", f"NT$ {grand_total/(land_area*floors/3.3058):,.0f} /坪")