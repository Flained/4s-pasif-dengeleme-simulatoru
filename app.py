import time
import streamlit as st
import plotly.graph_objects as go

DT = 60            # Her simülasyon adımı gerçekte kaç saniye (s)
C_ESDEGER = 9000   # Hücrenin voltaj-yük karşılığı (yaklaşık, sadeleştirilmiş model)

st.title("4S Pasif Dengeleme Simülatörü")

# ---------- YAN PANEL: BMS AYARLARI ----------
st.sidebar.header("BMS Ayarları")
V_BASLA = st.sidebar.slider("Dengeleme başlangıç voltajı (V)", 3.80, 4.20, 3.90, 0.01)
ESIK_MV = st.sidebar.slider("Fark eşiği (mV)", 5, 100, 20, 1)
R_DENGELE = st.sidebar.slider("Deşarj direnci (Ω)", 5, 50, 10, 1)
ESIK = ESIK_MV / 1000   # mV -> V

# ---------- HÜCRE KAYDIRICILARI ----------
v1 = st.slider("Hücre 1 voltajı (V)", 3.0, 4.2, 4.10, 0.005)
v2 = st.slider("Hücre 2 voltajı (V)", 3.0, 4.2, 4.00, 0.005)
v3 = st.slider("Hücre 3 voltajı (V)", 3.0, 4.2, 3.95, 0.005)
v4 = st.slider("Hücre 4 voltajı (V)", 3.0, 4.2, 3.92, 0.005)
voltajlar = [v1, v2, v3, v4]


# ---------- FONKSİYONLAR ----------
def aktif_hesapla(v):
    """Hangi hücrelerin direnci devrede? True/False listesi döndürür."""
    en_dusuk = min(v)
    return [(x > V_BASLA) and (x - en_dusuk > ESIK) for x in v]


def guc_hesapla(v, aktif):
    """Her hücre için dirençte harcanan gücü (W) hesaplar: P = V^2 / R."""
    return [(v[i] ** 2) / R_DENGELE if aktif[i] else 0 for i in range(4)]


def grafik_ciz(v, aktif):
    """Aktif hücreler kırmızı, diğerleri yeşil çubuk."""
    renkler = ["red" if a else "green" for a in aktif]
    fig = go.Figure(go.Bar(
        x=["Hücre 1", "Hücre 2", "Hücre 3", "Hücre 4"],
        y=v,
        marker_color=renkler,
        text=[f"{x:.3f} V" for x in v],
        textposition="outside",
    ))
    fig.update_layout(yaxis_range=[min(v) - 0.1, 4.3], yaxis_title="Voltaj (V)")
    return fig


def durum_yaz(aktif, guc):
    """Her hücre için ışık ve güç satırı hazırlar."""
    satirlar = []
    for i in range(4):
        if aktif[i]:
            satirlar.append(
                f"🔴 Hücre {i+1}: dengeleme direnci AKTİF, harcanan güç {guc[i]:.2f} W")
        else:
            satirlar.append(f"🟢 Hücre {i+1}: pasif")
    return "  \n".join(satirlar)


def zaman_grafigi(gecmis):
    """Voltajların zaman içindeki değişimini çizgi grafikle gösterir."""
    zaman = [k * DT / 60 for k in range(len(gecmis))]   # dakika
    fig = go.Figure()
    for i in range(4):
        fig.add_trace(go.Scatter(
            x=zaman, y=[g[i] for g in gecmis],
            mode="lines", name=f"Hücre {i+1}"))
    fig.add_hline(y=V_BASLA, line_dash="dash",
                  annotation_text="Dengeleme başlangıç eşiği")
    fig.update_layout(xaxis_title="Zaman (dakika)", yaxis_title="Voltaj (V)")
    return fig


def guc_grafigi(guc_gecmis):
    """Toplam harcanan gücün zaman içindeki değişimini çizer."""
    zaman = [k * DT / 60 for k in range(len(guc_gecmis))]   # dakika
    fig = go.Figure(go.Scatter(x=zaman, y=guc_gecmis, mode="lines", fill="tozeroy"))
    fig.update_layout(xaxis_title="Zaman (dakika)", yaxis_title="Toplam güç (W)")
    return fig


# ---------- EKRAN ----------
baslat = st.button("Dengelemeyi başlat")
grafik_alani = st.empty()
durum_alani = st.empty()
kol1, kol2 = st.columns(2)
guc_alani = kol1.empty()
enerji_alani = kol2.empty()
bilgi_alani = st.empty()
zaman_alani = st.empty()
guc_grafik_alani = st.empty()

if baslat:
    v = voltajlar.copy()
    gecmis = [v.copy()]       # her adımdaki voltajlar
    guc_gecmis = []           # her adımdaki toplam güç
    enerji_wh = 0.0           # toplam harcanan enerji (Wh)
    adim = 0
    while adim < 2000:
        aktif = aktif_hesapla(v)
        guc = guc_hesapla(v, aktif)
        toplam_guc = sum(guc)
        guc_gecmis.append(toplam_guc)

        grafik_alani.plotly_chart(grafik_ciz(v, aktif), key=f"grafik{adim}")
        durum_alani.markdown(durum_yaz(aktif, guc))
        guc_alani.metric("Toplam anlık güç", f"{toplam_guc:.2f} W")
        enerji_alani.metric("Toplam harcanan enerji", f"{enerji_wh:.3f} Wh")

        if not any(aktif):      # kimse aktif değilse dur
            break

        enerji_wh = enerji_wh + toplam_guc * DT / 3600   # E = P x t  (saniye -> saat)

        for i in range(4):
            if aktif[i]:
                akim = v[i] / R_DENGELE              # I = V / R
                v[i] = v[i] - akim * DT / C_ESDEGER  # çekilen yük kadar voltaj düşer

        gecmis.append(v.copy())
        adim = adim + 1
        time.sleep(0.1)

    sure_dk = adim * DT / 60
    fark_mv = (max(v) - min(v)) * 1000
    if fark_mv <= ESIK_MV:
        bilgi_alani.success(
            f"Hücreler dengelendi (fark {fark_mv:.0f} mV). "
            f"Gerçek süre: yaklaşık {sure_dk:.0f} dakika. "
            f"Isı olarak harcanan enerji: {enerji_wh:.3f} Wh.")
    else:
        bilgi_alani.warning(
            f"Dengeleme durdu ama {fark_mv:.0f} mV fark kaldı: kalan hücreler "
            f"{V_BASLA:.2f} V başlangıç eşiğinin altına indi. "
            f"Gerçek BMS'ler bu hücreleri şarj sırasında dengeler. "
            f"Gerçek süre: yaklaşık {sure_dk:.0f} dakika. "
            f"Isı olarak harcanan enerji: {enerji_wh:.3f} Wh.")
    enerji_alani.metric("Toplam harcanan enerji", f"{enerji_wh:.3f} Wh")
    zaman_alani.plotly_chart(zaman_grafigi(gecmis), key="zaman")
    guc_grafik_alani.plotly_chart(guc_grafigi(guc_gecmis), key="guc")
else:
    aktif = aktif_hesapla(voltajlar)
    guc = guc_hesapla(voltajlar, aktif)
    grafik_alani.plotly_chart(grafik_ciz(voltajlar, aktif), key="baslangic")
    durum_alani.markdown(durum_yaz(aktif, guc))
    guc_alani.metric("Toplam anlık güç", f"{sum(guc):.2f} W")
    enerji_alani.metric("Toplam harcanan enerji", "0.000 Wh")