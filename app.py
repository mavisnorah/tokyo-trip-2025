# -*- coding: utf-8 -*-
import streamlit as st
import requests
from datetime import date, timedelta
from streamlit_option_menu import option_menu
import pandas as pd
import pydeck as pdk

# ============ 1. 頁面設定 & CSS 美化 ============
st.set_page_config(page_title="Tokyo Trip 2025", page_icon="🗼", layout="centered")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@400;500;700&display=swap');
    
    .stApp { background-color: #F9F7F2; }
    
    h1, h2, h3, h4, h5, h6, p, div, span, button, a { 
        font-family: 'Zen Maru Gothic', sans-serif !important; 
        color: #594A3C; 
    }
    
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Hero Image */
    .hero-container {
        position: relative;
        width: 100%;
        height: 250px;
        border-radius: 20px;
        overflow: hidden;
        margin-bottom: 30px;
        box-shadow: 0 6px 20px rgba(0,0,0,0.1);
    }
    .hero-img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }
    .hero-title {
        position: absolute;
        bottom: 20px;
        left: 20px;
        color: white;
        background: rgba(90, 74, 60, 0.7);
        padding: 10px 20px;
        border-radius: 10px;
        backdrop-filter: blur(4px);
        box-shadow: 0 2px 10px rgba(0,0,0,0.2);
    }
    
    /* Timeline Card */
    .timeline-card {
        background: white;
        border-radius: 16px;
        padding: 0;
        margin-bottom: 20px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.03);
        border: 1px solid #EFEBE0;
        display: flex;
        overflow: hidden;
        min-height: 140px;
    }
    .card-left {
        width: 130px;
        min-width: 130px;
        background-color: #eee;
    }
    .card-img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }
    .card-right {
        padding: 15px;
        flex-grow: 1;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .time-badge {
        background-color: #C4B89B;
        color: white;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: bold;
        display: inline-block;
        margin-bottom: 6px;
    }
    .location-badge {
        background-color: #F2EFE9;
        color: #8C7B64;
        padding: 3px 8px;
        border-radius: 6px;
        font-size: 11px;
        margin-left: 8px;
    }
    .event-title {
        font-size: 16px;
        font-weight: 700;
        margin-bottom: 5px;
    }
    .event-desc {
        font-size: 13px;
        color: #887;
        line-height: 1.5;
        margin-bottom: 8px;
    }
    .addr-text {
        font-size: 11px;
        color: #B0A696;
        border-top: 1px dashed #eee;
        padding-top: 5px;
        margin-top: auto;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: transparent;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #EFEBE0;
        border-radius: 15px 15px 0 0;
        padding: 8px 16px;
        color: #8C7B64;
        border: none;
        font-size: 14px;
        font-family: 'Zen Maru Gothic', sans-serif;
    }
    .stTabs [aria-selected="true"] {
        background-color: #fff;
        color: #594A3C;
        font-weight: bold;
    }
    
    /* Flight Card CSS */
    .flight-card-container {
        background: white;
        border-radius: 16px;
        padding: 25px;
        border: 1px solid #EFEBE0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.03);
        margin-bottom: 20px;
        width: 100%;
        color: #594A3C;
    }
    .flight-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 10px;
    }
    .flight-tag {
        padding: 4px 10px; border-radius: 4px; font-size: 12px; font-weight: bold; margin-bottom: 5px; display: inline-block;
    }
    .flight-time { font-size: 20px; font-weight: bold; color: #594A3C; line-height: 1.2;}
    .flight-code { font-size: 12px; color: #999; }
    .flight-icon { text-align: center; color: #C4B89B; font-size: 12px; padding: 0 10px;}
    .divider { height: 1px; background-color: #eee; margin: 15px 0; border: none; border-top: 1px dashed #ddd; }
    
    /* Weather Card */
    .weather-card {
        background: white;
        padding: 15px; border-radius: 16px; 
        color: #594A3C; margin-bottom: 10px;
        border: 1px solid #EFEBE0; text-align: center;
        box-shadow: 0 4px 10px rgba(0,0,0,0.02);
    }
    </style>
""", unsafe_allow_html=True)

# ============ 2. 行程資料 (圖片來源已更新為 Wikimedia/Stable Unsplash) ============

itinerary_data = {
    "Day 1": {
        "date": "12/6（六）",
        "title": "抵達東京 & 惠比壽夜景",
        "hero_img": "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80",
        "schedule": [
            {
                "time": "17:00", "event": "Check-in Ginza 8 Inn", "loc": "銀座",
                "img": "https://images.unsplash.com/photo-1562663474-6cbb3eaa4d14?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "東京都中央区銀座8-14-2",
                "desc": "酒店位於銀座同新橋之間，交通極方便，放低行李之後就可以輕裝上陣啦。"
            },
            {
                "time": "19:00", "event": "爐端燒晚餐", "loc": "中目黑",
                "img": "https://images.unsplash.com/photo-1514362545857-3bc16c4c7d1b?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "東京都目黒区上目黒3-12",
                "desc": "炭火香氣十足！睇住師傅用木槳將燒好嘅魚遞過嚟，體驗滿分。"
            },
            {
                "time": "21:00", "event": "惠比壽花園 & 東京鐵塔", "loc": "惠比壽",
                "img": "https://images.unsplash.com/photo-1536098561742-ca998e48cbcc?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "東京都渋谷区恵比寿4-20",
                "desc": "必去38樓免費展望台「SKY LOUNGE」，可以清楚望到東京鐵塔！"
            },
        ]
    },
    "Day 2": {
        "date": "12/7（日）",
        "title": "文青散策：公園與咖啡",
        # Day 2 Banner: 東京秋天 (紅葉)
        "hero_img": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/80/Rikugien_Garden_in_Autumn.jpg/800px-Rikugien_Garden_in_Autumn.jpg",
        "schedule": [
            {
                "time": "09:00", "event": "Glitch Coffee", "loc": "銀座",
                "img": "https://images.unsplash.com/photo-1497935586351-b67a49e012bf?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "東京都千代田区神田錦町3-16",
                "desc": "啡迷必去！專攻淺烘焙單品豆，裝修充滿懷舊學術風。"
            },
            {
                "time": "10:15", "event": "六義園 紅葉", "loc": "文京區",
                "img": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/80/Rikugien_Garden_in_Autumn.jpg/640px-Rikugien_Garden_in_Autumn.jpg",
                "addr": "東京都文京区本駒込6-16-3",
                "desc": "傳統「回遊式築山泉水庭園」，12月頭仲見到紅葉尾聲。"
            },
            {
                "time": "12:30", "event": "日比谷公園", "loc": "千代田",
                # 日比谷公園 (噴水池與秋景) - Wikimedia
                "img": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7b/Hibiya_Park_Fountain_and_Marunouchi_buildings.jpg/640px-Hibiya_Park_Fountain_and_Marunouchi_buildings.jpg",
                "addr": "東京都千代田区日比谷公園",
                "desc": "市中心入面嘅大型洋風公園，行開銀座順便入去歇一歇。"
            },
            {
                "time": "14:00", "event": "東京國際論壇", "loc": "有樂町",
                "img": "https://images.unsplash.com/photo-1493780474015-ba834fd0ce2f?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "東京都千代田区丸の内3-5-1",
                "desc": "必到打卡位！建築設計好似一艘巨型玻璃船，光影線條極靚。"
            },
            {
                "time": "15:10", "event": "一保堂茶舖", "loc": "丸之內",
                "img": "https://images.unsplash.com/photo-1563822249548-9a72b6353cd1?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "東京都千代田区丸の内3-4-1",
                "desc": "源自京都嘅百年老店，焙茶（Hojicha）好香，買茶葉做手信一流。"
            },
            {
                "time": "15:45", "event": "Standard Products", "loc": "有樂町",
                "img": "https://images.unsplash.com/photo-1526434426615-1abe81efcb0b?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "東京都千代田区丸の内3-1-1",
                "desc": "Daiso 旗下嘅高質品牌，可以話係「平價版無印良品」。"
            },
            {
                "time": "17:30", "event": "銀座壽司晚餐", "loc": "銀座",
                "img": "https://images.unsplash.com/photo-1579584425555-c3ce17fd4351?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "東京都中央区銀座",
                "desc": "預約咗嘅壽司店，享受江戶前壽司。"
            }
        ]
    },
    "Day 3": {
        "date": "12/8（一）",
        "title": "潮流聖地：渋谷原宿",
        "hero_img": "https://images.unsplash.com/photo-1542051841857-5f90071e7989?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80",
        "schedule": [
            {
                "time": "09:00", "event": "Camelback 三文治", "loc": "渋谷",
                "img": "https://images.unsplash.com/photo-1554433607-66b5efe9d304?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "東京都渋谷区神山町42-2",
                "desc": "必試佢哋嘅「玉子三文治」，蛋味濃郁又滑，配埋自家拿鐵。"
            },
             {
                "time": "09:50", "event": "代代木公園", "loc": "渋谷",
                # 代代木公園 - 秋天紅葉 - Wikimedia
                "img": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c5/Autumn_foliage_in_Yoyogi_Park.jpg/640px-Autumn_foliage_in_Yoyogi_Park.jpg",
                "addr": "東京都渋谷区代々木神園町2-1",
                "desc": "東京最大嘅森林公園之一，深秋落葉鋪滿地好靚，紅葉黃葉交錯。"
            },
            {
                "time": "11:00", "event": "新宿御苑", "loc": "新宿",
                # 新宿御苑 - 紅葉 - Wikimedia
                "img": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9d/Shinjuku_Gyoen_National_Garden_-_autumn_leaves_02.jpg/640px-Shinjuku_Gyoen_National_Garden_-_autumn_leaves_02.jpg",
                "addr": "東京都新宿区内藤町11",
                "desc": "結合日式、英式同法式庭園設計。12月頭仲可以追到紅葉尾巴。"
            },
            {
                "time": "12:30", "event": "銀杏並木大道", "loc": "外苑前",
                # 銀杏並木 (黃色大道) - Wikimedia
                "img": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/58/Icho_Namiki_Ginkgo_Avenue.jpg/640px-Icho_Namiki_Ginkgo_Avenue.jpg",
                "addr": "東京都港区北青山2丁目",
                "desc": "兩排金色嘅尖塔型銀杏樹真係好震撼，好似行入咗金色隧道咁。"
            },
             {
                "time": "13:30", "event": "まい泉 炸豬扒", "loc": "表參道",
                "img": "https://images.unsplash.com/photo-1598514983318-2f64f8f4796c?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "東京都渋谷区神宮前4-8-5",
                "desc": "澡堂改建嘅本店，黑豚肉出名「用筷子都切得開」。"
            },
            {
                "time": "15:00", "event": "Patagonia & Arc’teryx", "loc": "原宿",
                "img": "https://images.unsplash.com/photo-1591085686350-798c0f9faa7f?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "東京都渋谷区神宮前",
                "desc": "原宿 Flagship 級別，款式同 Size 比較齊全。"
            },
            {
                "time": "16:30", "event": "六本木夜景", "loc": "六本木",
                "img": "https://images.unsplash.com/photo-1503899036084-c55cdd92da26?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "東京都港区六本木6-10-1",
                "desc": "少數可以「平視」望到東京鐵塔全貌嘅地方，夜景層次感贏晒 Skytree。"
            }
        ]
    },
    "Day 4": {
        "date": "12/9（二）",
        "title": "最後衝刺：新宿購物",
        "hero_img": "https://images.unsplash.com/photo-1569974498991-d3c12a504f95?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80",
        "schedule": [
             {
                "time": "10:15", "event": "東京站 GRANSTA", "loc": "東京站",
                # 東京站 (紅磚) - Wikimedia
                "img": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/ce/Tokyo_Station_Marunouchi_Building_2018.jpg/640px-Tokyo_Station_Marunouchi_Building_2018.jpg",
                "addr": "JR東京駅構内",
                "desc": "手信戰場！記得影埋東京站紅磚外牆，入咗閘之後 GRANSTA 買手信。"
            },
            {
                "time": "12:00", "event": "六重亭 和牛", "loc": "渋谷",
                "img": "https://images.unsplash.com/photo-1559339352-11d035aa65de?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "東京都渋谷区渋谷2-22-14",
                "desc": "臨走前對自己好啲！呢度嘅和牛飯或者壽喜燒品質好高，入口即溶。"
            },
             {
                "time": "13:20", "event": "Mont-Bell", "loc": "新宿",
                # Mont-Bell (羽絨外套) - Unsplash Stable
                "img": "https://images.unsplash.com/photo-1591047139829-d91aecb6caea?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "東京都新宿区新宿4-1-10",
                "desc": "日本國民戶外品牌，性價比極高！Gore-tex 風褸、羽絨比香港平一大截。"
            },
            {
                "time": "15:30", "event": "出發去機場", "loc": "交通",
                "img": "https://images.unsplash.com/photo-1473862170180-84427c485aca?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "Skyliner / N'EX",
                "desc": "拎埋行李，準備搭車入機場。"
            },
            {
                "time": "18:00", "event": "回程香港", "loc": "成田機場",
                "img": "https://images.unsplash.com/photo-1436491865332-7a61a109cc05?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80",
                "addr": "NRT Terminal 1",
                "desc": "再見東京！記得買定免稅品啊。"
            }
        ]
    }
}

# ============ 3. 地圖資料 ============
map_data = pd.DataFrame({
    'name': [
        'D1: Ginza 8 Inn', 'D1: 中目黑', 'D1: 惠比壽花園', 
        'D2: Glitch Coffee', 'D2: 六義園', 'D2: 日比谷公園', 'D2: 東京國際論壇', 'D2: 一保堂', 'D2: Standard Products',
        'D3: Camelback', 'D3: 代代木公園', 'D3: 新宿御苑', 'D3: 銀杏並木', 'D3: まい泉', 'D3: Patagonia', 'D3: 六本木',
        'D4: 東京站', 'D4: 六重亭', 'D4: Mont-Bell'
    ],
    'lat': [
        35.6698, 35.6442, 35.6423,
        35.6716, 35.7317, 35.6736, 35.6764, 35.6780, 35.6760,
        35.6644, 35.6710, 35.6851, 35.6726, 35.6666, 35.6660, 35.6604,
        35.6812, 35.6595, 35.6896
    ],
    'lon': [
        139.7610, 139.6989, 139.7132,
        139.7645, 139.7464, 139.7560, 139.7635, 139.7610, 139.7620,
        139.6950, 139.6955, 139.7100, 139.7175, 139.7100, 139.7060, 139.7292,
        139.7671, 139.7020, 139.7030
    ],
})

# ============ 4. 主選單 ============

selected = option_menu(
    menu_title=None,
    options=["行程", "地圖", "天氣", "資訊"],
    icons=["journal-richtext", "map-fill", "cloud-sun-fill", "info-circle-fill"],
    default_index=0, orientation="horizontal",
    styles={
        "container": {"padding": "0!important", "background-color": "transparent"},
        "icon": {"color": "#8C7B64", "font-size": "16px"}, 
        "nav-link": {"font-size": "15px", "text-align": "center", "margin": "0px", "font-family": "Zen Maru Gothic"},
        "nav-link-selected": {"background-color": "#C4B89B", "color": "white", "border-radius": "20px"},
    }
)

st.write("") 

# ============ 5. 內容顯示 ============

if selected == "行程":
    
    tab1, tab2, tab3, tab4 = st.tabs(["DAY 1", "DAY 2", "DAY 3", "DAY 4"])
    
    for tab, day_key in zip([tab1, tab2, tab3, tab4], itinerary_data.keys()):
        with tab:
            data = itinerary_data[day_key]
            
            # Hero Image
            st.markdown(f"""
            <div class="hero-container">
                <img src="{data['hero_img']}" class="hero-img">
                <div class="hero-title">
                    <h2 style='color:white; margin:0; text-shadow: 0 2px 4px rgba(0,0,0,0.5); font-size:22px;'>{data['date']} {data['title']}</h2>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Cards
            for item in data['schedule']:
                img_url = item.get('img', 'https://images.unsplash.com/photo-1503899036084-c55cdd92da26?w=400')
                
                st.markdown(f"""
<div class="timeline-card">
    <div class="card-left">
        <img src="{img_url}" class="card-img">
    </div>
    <div class="card-right">
        <div>
            <div class="time-badge">{item['time']}</div>
            <span class="location-badge">📍 {item.get('loc', '')}</span>
        </div>
        <div class="event-title">{item['event']}</div>
        <div class="event-desc">{item.get('desc', '')}</div>
        <div class="addr-text">
            {item.get('addr', '')}
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

elif selected == "地圖":
    st.subheader("🗺️ 行程地圖")
    st.info("💡 地圖標記已加入 D1/D2 方便識別")
    
    # 設定地圖初始視角
    view_state = pdk.ViewState(
        latitude=35.6800, 
        longitude=139.7300, 
        zoom=11.5,
        pitch=0
    )
    
    # 設定地圖圖層
    layer = pdk.Layer(
        "ScatterplotLayer",
        map_data,
        get_position='[lon, lat]',
        get_color='[196, 184, 155, 220]', # 啡金色
        get_radius=400,
        pickable=True,
        stroked=True,
        filled=True,
        radius_min_pixels=6,
        radius_max_pixels=30,
        line_width_min_pixels=2,
        get_line_color=[255, 255, 255]
    )
    
    # 渲染地圖
    st.pydeck_chart(pdk.Deck(
        map_style="light",
        initial_view_state=view_state,
        layers=[layer],
        tooltip={"text": "{name}"}
    ))

elif selected == "天氣":
    st.subheader("🌤️ 東京天氣預報")
    
    try:
        lat, lon = 35.6804, 139.7690
        today = date.today()
        end = today + timedelta(days=5)
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&daily=temperature_2m_max,temperature_2m_min,weathercode&timezone=Asia%2FTokyo&start_date={today}&end_date={end}"
        
        res = requests.get(url, timeout=5)
        data = res.json()
        daily = data['daily']
        
        cols = st.columns(3)
        for i in range(min(6, len(daily['time']))):
            d = daily['time'][i]
            hi = daily['temperature_2m_max'][i]
            lo = daily['temperature_2m_min'][i]
            code = daily['weathercode'][i]
            
            icon = "☁️"
            if code <= 3: icon = "☀️"
            elif code <= 45: icon = "⛅"
            elif code <= 60: icon = "🌧️"
            elif code > 60: icon = "⛈️"
            
            with cols[i % 3]:
                st.markdown(f"""
                <div class='weather-card'>
                    <div style='font-size:0.9em; opacity:0.6; margin-bottom:5px'>{d}</div>
                    <div style='font-size:2.5em; margin: 10px 0;'>{icon}</div>
                    <div style='font-weight:bold; color:#8C7B64'>{lo}° - {hi}°</div>
                </div>
                """, unsafe_allow_html=True)
    except:
        st.warning("天氣載入失敗")

elif selected == "資訊":
    st.subheader("✈️ 航班資料")
    
    # 這裡將 HTML 寫成單行或靠左，避免被解析成 Code Block
    flight_html = """
<div class="flight-card-container">
    <div class="flight-row">
        <div style="flex:1">
            <span class="flight-tag" style="background:#E3F2FD; color:#1565C0;">去程</span>
            <div style="font-weight:bold;">HK Airlines</div>
        </div>
        <div style="text-align:right;">
            <div class="flight-time">09:00</div>
            <div class="flight-code">HKG</div>
        </div>
        <div class="flight-icon">
            ✈️<br><span style="font-size:10px">4h30m</span>
        </div>
        <div style="text-align:left;">
            <div class="flight-time">14:00</div>
            <div class="flight-code">NRT</div>
        </div>
    </div>
    <hr class="divider">
    <div class="flight-row">
        <div style="flex:1">
            <span class="flight-tag" style="background:#FCE4EC; color:#C2185B;">回程</span>
            <div style="font-weight:bold;">HK Express</div>
        </div>
         <div style="text-align:right;">
            <div class="flight-time">18:00</div>
            <div class="flight-code">NRT</div>
        </div>
        <div class="flight-icon">
            ✈️<br><span style="font-size:10px">4h30m</span>
        </div>
        <div style="text-align:left;">
            <div class="flight-time">22:30</div>
            <div class="flight-code">HKG</div>
        </div>
    </div>
</div>
"""
    st.markdown(flight_html, unsafe_allow_html=True)

    st.info("💡 貼士：回程記得預早 2.5 小時到達成田機場，過關人流比較多。")
