Okul Adı : Bursa Uludağ Üniversitesi Gemlik Asımkocabıyık Meslek Yüksekokulu

Proje Kodu Adı : Proje 3.3: 4 Hücreli (4S) Mini Batarya Pasif Dengeleme Simülatörü

1. Öğrenci adı soyadı : Mustafa Alperen Çakır
2. 
3. Öğrenci adı soyadı : Burak Ateşlioğlu
4. 
Ders Kodu - adı : EHAZ101 - HİBRİD VE ELEKTRİK MOTORLU TAŞITLAR TEKNOLOJİSİ

Dersin Hocası : Dr. Ögr. Üyesi AHMET KARAKÜÇÜK




## 1. Projenin Adı ve Amacı

Bu proje, 4 hücreli seri (4S, 14.8 V nominal) bir Li-ion bataryada pasif hücre dengelemeyi simüle eden bir Streamlit uygulamasıdır. Seri bağlı hücreler zamanla birbirinden farklı voltaja ulaşabilir. Bu fark, aşırı şarj ve kapasite kaybına yol açar. Uygulama, voltajı yüksek hücrelerin deşarj dirençlerinin nasıl devreye girdiğini, voltajların nasıl dengelendiğini ve bu sırada ısı olarak ne kadar güç ve enerji harcandığını gösterir.

**Hazırlayanlar:** Mustafa Alperen ÇAKIR ve Burak ATEŞLİOĞLU 

**Okul:** Bursa Uludağ Üniversitesi Gemlik Meslek Yüksekokulu, Hibrid ve Elektrikli Taşıtlar Teknolojisi

## 2. Kullanılan Açık Veri Kaynağı

BMS eşik değerleri, Texas Instruments BQ76952 / BQ76920 BMS entegrelerinin uygulama notlarındaki mantığa göre ayarlanmıştır (ti.com). Parametreler `data/ornek_veri.csv` dosyasındadır:

| Parametre | Değer |
|---|---|
| Dengeleme başlangıç voltajı | 3.90 V |
| Hücreler arası fark eşiği | 20 mV |
| Deşarj direnci | 10 Ω |

Yan panelden bu değerler değiştirilebilir.

## 3. Nasıl Çalıştırılır?

```
pip install -r requirements.txt
python -m streamlit run app.py
```

**Canlı demo:** https://4s-pasif-dengeleme-simulatoru.streamlit.app/

## 4. Kullanılan Formüller

- Paket voltajı: V_paket = V1 + V2 + V3 + V4
- Dengeleme akımı: I = V / R
- Harcanan güç: P = V² / R
- Harcanan enerji: E = P × t

- 


