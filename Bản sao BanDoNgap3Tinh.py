import os
import re
import ssl
import json
import urllib.request
import webbrowser
import folium

ssl._create_default_https_context = ssl._create_unverified_context

cache_geojson = os.path.abspath("ranh_gioi_3_tinh.geojson")

# 1. Thử tải dữ liệu địa lý thật 3 tỉnh (Nếu mạng bị chặn Proxy sẽ tự động dùng dữ liệu tích hợp sẵn)
if not os.path.exists(cache_geojson):
    print("Đang kết nối tải dữ liệu địa lý 3 tỉnh...")
    cac_tinh = [
        ("Ben Tre", "https://openstreetmap.org"),
        ("Vinh Long", "https://openstreetmap.org"),
        ("Tra Vinh", "https://openstreetmap.org")
    ]

    features = []
    try:
        for ten, url in cac_tinh:
            req = urllib.request.Request(url, headers={'User-Agent': 'BanDoNgapKHKT/1.0'})
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                if data and 'geojson' in data[0]:
                    features.append({
                        "type": "Feature",
                        "properties": {"display_name": f"Tỉnh {ten}"},
                        "geometry": data[0]['geojson']
                    })
    except Exception as e:
        print("⚠️ Mạng đang bị chặn Proxy, chuyển sang chế độ bản đồ Offline tích hợp sẵn!")

    # Nếu chưa tải được từ mạng, dùng ranh giới đa giác chuẩn của 3 tỉnh tích hợp sẵn
    if not features:
        features = [
            {
                "type": "Feature",
                "properties": {"display_name": "Tỉnh Bến Tre (3 Cù lao)"},
                "geometry": {"type": "Polygon", "coordinates": [
                    [[106.03, 10.33], [106.42, 10.35], [106.78, 10.12], [106.58, 9.81], [106.15, 10.05],
                     [106.03, 10.33]]]}
            },
            {
                "type": "Feature",
                "properties": {"display_name": "Tỉnh Vĩnh Long"},
                "geometry": {"type": "Polygon", "coordinates": [
                    [[105.70, 10.32], [106.15, 10.33], [106.28, 10.05], [105.90, 9.88], [105.70, 10.10],
                     [105.70, 10.32]]]}
            },
            {
                "type": "Feature",
                "properties": {"display_name": "Tỉnh Trà Vinh"},
                "geometry": {"type": "Polygon", "coordinates": [
                    [[105.95, 9.98], [106.48, 10.05], [106.58, 9.65], [106.18, 9.55], [105.95, 9.80], [105.95, 9.98]]]}
            }
        ]

    with open(cache_geojson, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": features}, f, ensure_ascii=False)

# 2. Khởi tạo bản đồ Radar Khí tượng Thủy văn
m = folium.Map(location=[10.0500, 106.2500], zoom_start=10, tiles=None)

folium.GeoJson(
    cache_geojson,
    name="Ranh giới 3 Tỉnh (Offline)",
    style_function=lambda x: {
        'fillColor': '#1b4332',
        'color': '#52b788',
        'weight': 2,
        'fillOpacity': 0.85
    },
    tooltip=folium.GeoJsonTooltip(fields=['display_name'], aliases=['Khu vực:'])
).add_to(m)

folium.TileLayer(
    tiles='https://arcgisonline.com{z}/{y}/{x}',
    attr='Esri World Imagery',
    name='🛰️ Ảnh Vệ tinh (Online)',
    overlay=True,
    show=True
).add_to(m)

folium.LayerControl(position='topleft').add_to(m)

temp_file = os.path.abspath("temp_map.html")
m.save(temp_file)

# 3. Nhúng Bảng điều khiển tương tác
with open(temp_file, "r", encoding="utf-8") as f:
    raw_html = f.read()

map_var = re.search(r'var (map_[a-z0-9]+) = L\.map', raw_html).group(1)

custom_ui = f"""
<style>
    html, body {{ width: 100%; height: 100%; margin: 0; padding: 0; overflow: hidden; background: #0b132b; font-family: Arial, sans-serif; }}
    #{map_var} {{ position: absolute !important; top: 0; bottom: 0; left: 0; right: 330px; width: auto !important; height: 100% !important; background: #0b132b !important; }}
    #panel {{ position: absolute; top: 0; bottom: 0; right: 0; width: 330px; padding: 20px; box-sizing: border-box; background: #1e1e1e; color: white; border-left: 2px solid #333; z-index: 9999; overflow-y: auto; }}
    h2 {{ color: #00ffff; font-size: 18px; text-align: center; margin-top: 0; margin-bottom: 15px; }}
    .btn-loc {{ display: block; width: 100%; padding: 10px; margin: 6px 0; background: #333; color: white; border: none; border-radius: 5px; cursor: pointer; font-weight: bold; text-align: left; }}
    .btn-loc:hover {{ background: #555; }}
    input[type=range] {{ width: 100%; margin: 10px 0; }}
    #btn-cong {{ width: 100%; padding: 12px; margin-top: 15px; background: #2e8b57; color: white; border: none; border-radius: 5px; font-weight: bold; cursor: pointer; }}
    #status {{ margin-top: 15px; color: #ffd700; font-style: italic; text-align: center; font-size: 14px; }}
</style>

<div id="panel">
    <h2>BẢN ĐỒ NGẬP 3 TỈNH</h2>
    <p style="font-size: 13px; color: #ccc; font-weight: bold; margin-bottom: 8px;">1. Chọn khu vực quan sát:</p>
    <button class="btn-loc" onclick="bayToi(10.2415, 106.3754, 13, 'TP. Bến Tre')">📍 TP. Bến Tre</button>
    <button class="btn-loc" onclick="bayToi(10.2537, 105.9722, 13, 'TP. Vĩnh Long')">📍 TP. Vĩnh Long</button>
    <button class="btn-loc" onclick="bayToi(9.9347, 106.3453, 13, 'TP. Trà Vinh')">📍 TP. Trà Vinh</button>
    <button class="btn-loc" onclick="bayToi(10.0500, 106.2500, 10, 'Toàn cảnh 3 Tỉnh')">🌐 Toàn cảnh 3 Tỉnh</button>

    <div style="margin-top: 20px;">
        <p style="font-size: 13px; color: #ccc; font-weight: bold; margin-bottom: 10px;">2. Thiết lập thông số thiên tai:</p>
        <label>Mực nước triều cường: <span id="val-trieu" style="color:#00ffff; font-weight:bold;">1.8</span> m</label>
        <input type="range" id="slider-trieu" min="1.0" max="3.0" step="0.1" value="1.8" oninput="capNhat()">

        <label>Lượng mưa: <span id="val-mua" style="color:#00ffff; font-weight:bold;">50</span> mm/giờ</label>
        <input type="range" id="slider-mua" min="0" max="200" step="10" value="50" oninput="capNhat()">

        <button id="btn-cong" onclick="doiCong()">CỐNG THOÁT: ĐANG MỞ</button>
    </div>
    <div id="status">Đang xem: Toàn cảnh 3 Tỉnh</div>
</div>

<script>
    setTimeout(function() {{ {map_var}.invalidateSize(); }}, 300);

    var congMo = true;
    var lopNgap = L.layerGroup().addTo({map_var});

    var cacVungTrung = [
        {{ ten: "Ven sông Bến Tre", caoDo: 1.5, coords: [[10.2365, 106.3680], [10.2388, 106.3820], [10.2360, 106.3830], [10.2340, 106.3690]] }},
        {{ ten: "Hồ Trúc Giang (Bến Tre)", caoDo: 1.8, coords: [[10.2435, 106.3735], [10.2445, 106.3775], [10.2410, 106.3780], [10.2405, 106.3735]] }},
        {{ ten: "Ven sông Tiền (Vĩnh Long)", caoDo: 1.6, coords: [[10.2560, 105.9650], [10.2580, 105.9800], [10.2545, 105.9810], [10.2530, 105.9660]] }},
        {{ ten: "Trung tâm TP. Trà Vinh", caoDo: 1.7, coords: [[9.9380, 106.3380], [9.9400, 106.3480], [9.9330, 106.3490], [9.9320, 106.3390]] }}
    ];

    function bayToi(lat, lon, zoom, ten) {{
        {map_var}.flyTo([lat, lon], zoom);
        document.getElementById('status').innerText = "Đang xem: " + ten;
    }}

    function doiCong() {{
        congMo = !congMo;
        var btn = document.getElementById('btn-cong');
        if (congMo) {{
            btn.innerText = "CỐNG THOÁT: ĐANG MỞ";
            btn.style.background = "#2e8b57";
        }} else {{
            btn.innerText = "CỐNG THOÁT: BỊ NGHẸT";
            btn.style.background = "#dc143c";
        }}
        capNhat();
    }}

    function capNhat() {{
        var trieu = parseFloat(document.getElementById('slider-trieu').value);
        var mua = parseInt(document.getElementById('slider-mua').value);
        document.getElementById('val-trieu').innerText = trieu.toFixed(1);
        document.getElementById('val-mua').innerText = mua;

        lopNgap.clearLayers();
        var heSoCong = congMo ? 0.002 : 0.006;
        var mucNuocTong = trieu + (mua * heSoCong);

        cacVungTrung.forEach(function(vung) {{
            if (mucNuocTong > vung.caoDo) {{
                var doSau = mucNuocTong - vung.caoDo;
                var mau = doSau < 0.5 ? "#00a8ff" : "#ff3300";
                L.polygon(vung.coords, {{
                    color: "#ffffff",
                    weight: 1,
                    fillColor: mau,
                    fillOpacity: 0.7
                }}).bindPopup("<b>" + vung.ten + "</b><br>Độ sâu ngập: " + doSau.toFixed(2) + " m").addTo(lopNgap);
            }}
        }});
    }}

    setTimeout(capNhat, 400);
</script>
"""

final_html = raw_html.replace("</body>", custom_ui + "</body>")
output_file = os.path.abspath("BanDo_3Tinh_ChinhThuc.html")
with open(output_file, "w", encoding="utf-8") as f:
    f.write(final_html)

webbrowser.open(f"file://{output_file}")
print(f"✅ Hoàn tất! Mở file tại: {output_file}")
