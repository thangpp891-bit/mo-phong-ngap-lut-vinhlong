var svg = document.getElementById("ban-do-svg");
var hopThongTin = document.getElementById("bang-thong-tin");
var congMo = true;
var vx = 0, vy = 0, vw = 1000, vh = 800;

function doiToaDo(kd, vd) {
    return [((kd - 105.65) / 1.20) * 1000, 800 - ((vd - 9.50) / 0.90) * 800];
}

function trichVong(mang, kq) {
    if (!Array.isArray(mang) || mang.length === 0) return;
    if (Array.isArray(mang[0]) && typeof mang[0][0] === "number") {
        kq.push(mang);
    } else {
        for (var i = 0; i < mang.length; i++) {
            trichVong(mang[i], kq);
        }
    }
}

var dsVe = [];
if (typeof DU_LIEU_BAN_DO !== "undefined") {
    for (var i = 0; i < DU_LIEU_BAN_DO.length; i++) {
        var item = DU_LIEU_BAN_DO[i];
        var vongList = [];
        trichVong(item.toa_do, vongList);
        var d = "", tx = 0, ty = 0, dem = 0;

        for (var iv = 0; iv < vongList.length; iv++) {
            var vong = vongList[iv];
            for (var ip = 0; ip < vong.length; ip++) {
                var p = doiToaDo(vong[ip][0], vong[ip][1]);
                d += (ip === 0 ? "M" : "L") + p[0].toFixed(1) + "," + p[1].toFixed(1) + " ";
                if (iv === 0 && ip % 3 === 0) {
                    tx += p[0];
                    ty += p[1];
                    dem++;
                }
            }
            d += "Z ";
        }

        var path = document.createElementNS("http://w3.org", "path");
        path.setAttribute("d", d);
        path.setAttribute("class", "vung-huyen");
        svg.appendChild(path);

        if (dem > 0) {
            var txt = document.createElementNS("http://w3.org", "text");
            txt.setAttribute("x", tx / dem);
            txt.setAttribute("y", ty / dem);
            txt.setAttribute("class", "nhan-ten");
            txt.textContent = item.huyen;
            svg.appendChild(txt);
        }
        dsVe.push({ el: path, info: item });
    }
}

var tuyenQL = [
    "M579.2,55.1 L604.2,141.3 L566.7,248.9 L558.3,368.9 L579.2,413.3",
    "M604.2,141.3 L400.0,120.0 L268.3,130.7",
    "M268.3,130.7 L437.5,271.1 L579.2,413.3",
    "M145.8,297.8 L229.2,386.7 L345.8,457.8 L454.2,528.9 L504.2,626.7",
    "M212.5,111.1 L268.3,130.7 L137.5,324.4"
];
for (var q = 0; q < tuyenQL.length; q++) {
    var pql = document.createElementNS("http://w3.org", "path");
    pql.setAttribute("d", tuyenQL[q]);
    pql.setAttribute("class", "duong-quoc-lo");
    svg.appendChild(pql);
}

function suaViewBox() { svg.setAttribute("viewBox", vx + " " + vy + " " + vw + " " + vh); }
function phongTo(k) {
    var rw = vw / k, rh = vh / k;
    vx += (vw - rw) / 2; vy += (vh - rh) / 2;
    vw = rw; vh = rh; suaViewBox();
}
function xemTinh(cx, cy, z) { vw = 1000 / z; vh = 800 / z; vx = cx - vw / 2; vy = cy - vh / 2; suaViewBox(); }

document.getElementById("z-in").onclick = function() { phongTo(1.25); };
document.getElementById("z-out").onclick = function() { phongTo(0.8); };
document.getElementById("z-reset").onclick = function() { vx = 0; vy = 0; vw = 1000; vh = 800; suaViewBox(); };
document.getElementById("btn-bt").onclick = function() { xemTinh(666, 280, 2.0); };
document.getElementById("btn-vl").onclick = function() { xemTinh(275, 250, 2.0); };
document.getElementById("btn-tv").onclick = function() { xemTinh(558, 515, 2.0); };
document.getElementById("btn-all").onclick = function() { vx = 0; vy = 0; vw = 1000; vh = 800; suaViewBox(); };

var keo = false, cx0 = 0, cy0 = 0;
svg.onmousedown = function(e) { keo = true; cx0 = e.clientX; cy0 = e.clientY; };
window.onmousemove = function(e) {
    if (!keo) return;
    vx -= (e.clientX - cx0) * (vw / svg.clientWidth);
    vy -= (e.clientY - cy0) * (vh / svg.clientHeight);
    cx0 = e.clientX; cy0 = e.clientY; suaViewBox();
};
window.onmouseup = function() { keo = false; };

var thanhTrieu = document.getElementById("thanh-trieu");
var thanhMua = document.getElementById("thanh-mua");
var nutCong = document.getElementById("btn-cong");

function capNhat() {
    var trieu = parseFloat(thanhTrieu.value);
    var mua = parseInt(thanhMua.value);
    document.getElementById("hien-trieu").innerText = trieu.toFixed(2);
    document.getElementById("hien-mua").innerText = mua;

    var mucNuoc = trieu + (mua * (congMo ? 0.0012 : 0.0035));
    var demNgap = 0, baoCao = "";

    for (var i = 0; i < dsVe.length; i++) {
        (function(item) {
            var sau = mucNuoc - item.info.cao_do;
            var mau = "#e9f5db";
            if (sau > 0.50) mau = "#d62828";
            else if (sau > 0.25) mau = "#f77f00";
            else if (sau > 0) mau = "#ffd166";
            item.el.setAttribute("fill", mau);

            if (sau > 0) {
                demNgap++;
                var cap = sau > 0.5 ? "🔴 Cấp 3" : (sau > 0.25 ? "🟠 Cấp 2" : "🟡 Cấp 1");
                baoCao += "<div>" + cap + " " + item.info.huyen + " (" + item.info.tinh + "): +" + sau.toFixed(2) + "m</div>";
            }

            item.el.onmousemove = function(e) {
                hopThongTin.style.display = "block";
                hopThongTin.style.left = (e.clientX + 15) + "px";
                hopThongTin.style.top = (e.clientY + 15) + "px";
                var tt = sau > 0 ? "Ngập sâu: +" + sau.toFixed(2) + " m" : "An toàn";
                hopThongTin.innerText = item.info.huyen + " - " + item.info.tinh + " | Cao độ: " + item.info.cao_do + "m | Mực nước: " + mucNuoc.toFixed(2) + "m | " + tt;
            };
            item.el.onmouseleave = function() { hopThongTin.style.display = "none"; };
        })(dsVe[i]);
    }

    document.getElementById("thong-ke").innerText = "Cảnh báo: " + demNgap + " / " + dsVe.length + " Huyện, Thị xã bị ngập";
    document.getElementById("bao-cao").innerHTML = baoCao || "Tất cả " + dsVe.length + " đơn vị hành chính đang an toàn.";
}

thanhTrieu.oninput = capNhat;
thanhMua.oninput = capNhat;
nutCong.onclick = function() {
    congMo = !congMo;
    nutCong.innerText = congMo ? "HỆ THỐNG CỐNG NGĂN TRIỀU: MỞ" : "HỆ THỐNG CỐNG NGĂN TRIỀU: ĐÓNG / NGHẸT";
    nutCong.style.background = congMo ? "#2a9d8f" : "#d62828";
    capNhat();
};

capNhat();
