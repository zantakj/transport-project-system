import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import calculations as calc
import database as db
from common import COLORS, PLOT, baht, fuel_notice, get_data, kpi, num, sidebar_filters, th_month

st.title("🌿 น้ำมันและคาร์บอน")
t, o, p = get_data()
df, do, months, whole = sidebar_filters(t, o)
k = calc.summarize(df, do, p, months, whole)
fuel_notice(k)
fuel = k["fuel_cost"] if pd.notna(k["fuel_cost"]) else 0
prices = df.groupby("Year_Month")["Fuel_Price"].first()
rows = "\n".join(f"| {th_month(m_)} | {g['Fuel_L'].sum():,.2f} | {prices[m_]:.2f} | {g['Fuel_Cost_THB'].sum():,.2f} |"
                 for m_, g in df.groupby("Year_Month"))

st.markdown("##### เชื้อเพลิง (ค่าประมาณจากระยะทาง)")
c = st.columns(2)
kpi(c[0], "liters", "⛽ ปริมาณการใช้เชื้อเพลิง", num(k["fuel_l"], 0, " ลิตร"), f"ระยะทาง ÷ {p['km_per_l']:g} กม./ลิตร", f"""
**ทำไมเป็นค่าประมาณ:** บริษัทไม่มีบันทึกการเติมน้ำมันจริง จึงประมาณจากระยะทาง

**สูตร:** ปริมาณเชื้อเพลิง = ระยะทาง ÷ {p['km_per_l']:g} กม./ลิตร
= {k['km']:,.2f} ÷ {p['km_per_l']:g} = **{k['fuel_l']:,.2f} ลิตร**

อัตรา {p['km_per_l']:g} กม./ลิตร บริษัทกำหนด สอดคล้องกับกรมการขนส่งทางบก (2560) ที่ 10.5–11.73 กม./ลิตร
""")
kpi(c[1], "fuelcost", "💸 ค่าน้ำมัน", baht(k["fuel_cost"]), "ลิตร × ราคาดีเซลเฉลี่ยรายเดือน", f"""
**สูตร:** ค่าน้ำมัน = ปริมาณเชื้อเพลิง × ราคาดีเซลเฉลี่ยของเดือนนั้น

| เดือน | ลิตร | บาท/ลิตร | บาท |
|---|---:|---:|---:|
{rows}

**รวม {fuel:,.2f} บาท** · ราคาดีเซล B7 ของ ปตท. เขตกรุงเทพฯ ([🔗 ดูราคาน้ำมัน ปตท.]({db.FUEL_URL})) แก้ไขได้ที่หน้าตั้งค่าพารามิเตอร์
""", "warn")

st.markdown("##### ก๊าซเรือนกระจก (Carbon Footprint)")
ef1, ef2, ef = p["ef_scope1"], p["ef_biogenic"], calc.ef_total(p)
c = st.columns(3)
kpi(c[0], "scope1", "🏭 Scope 1 (ดีเซล B7)", num(k["scope1"] / 1000, 2, " ตัน CO₂e"), f"ลิตร × {ef1:.4f}", f"""
**ความหมาย:** การปล่อยทางตรงจากรถของบริษัทที่เผาไหม้น้ำมันเอง นับ CO₂ จากน้ำมันฟอสซิล, CH₄ และ N₂O

**สูตร:** Scope 1 = ปริมาณเชื้อเพลิง × ค่า EF Scope 1
= {k['fuel_l']:,.2f} × {ef1:.4f} = **{k['scope1']:,.2f} กก. ({k['scope1'] / 1000:,.2f} ตัน)**

**ที่มาค่า EF:** ตารางของ อบก. ฉบับ ก.พ. 2569 หมวด On-road vehicles แถว "Diesel B7: Report in Scope 1"

| ส่วนประกอบ | kgCO₂e/ลิตร |
|---|---:|
| CO₂ จากน้ำมันฟอสซิล | 2.5098 |
| CH₄ และ N₂O (แปลงเป็น CO₂e แล้ว) | 0.0406 |
| **รวม (คอลัมน์ Total)** | **2.5504** |
""", "good")
kpi(c[1], "biogenic", "🌱 Biogenic CO₂", num(k["biogenic"] / 1000, 2, " ตัน CO₂"), f"ลิตร × {ef2:.4f}", f"""
**ความหมาย:** CO₂ จากไบโอดีเซลที่ผสมอยู่ 7% ในน้ำมัน B7 ซึ่งมาจากพืช จึงรายงานแยกจาก Scope 1

**สูตร:** Biogenic CO₂ = ปริมาณเชื้อเพลิง × ค่า EF Biogenic
= {k['fuel_l']:,.2f} × {ef2:.4f} = **{k['biogenic']:,.2f} กก. ({k['biogenic'] / 1000:,.2f} ตัน)**

**ที่มาค่า EF:** ตารางของ อบก. ฉบับ ก.พ. 2569 หมวด On-road vehicles
แถว "Diesel B7: Report in Biogenic CO₂ emissions" = 0.1151 kgCO₂/ลิตร
""", "good")
kpi(c[2], "co2", "🌿 ปริมาณการปล่อยรวม (Scope 1 + Biogenic)", num(k["co2"] / 1000, 2, " ตัน CO₂e"),
    f"{num(k['co2_trip'], 2)} กก./เที่ยว", f"""
**วิธี:** Fuel-Based Method ตาม IPCC (2006) คิดแยก 2 ส่วนแล้วนำมารวมกัน

| ส่วน | ลิตร × EF | กก. | ตัน |
|---|---|---:|---:|
| Scope 1 | {k['fuel_l']:,.2f} × {ef1:.4f} | {k['scope1']:,.2f} | {k['scope1'] / 1000:,.2f} |
| Biogenic CO₂ | {k['fuel_l']:,.2f} × {ef2:.4f} | {k['biogenic']:,.2f} | {k['biogenic'] / 1000:,.2f} |
| **รวม** | {k['fuel_l']:,.2f} × {ef:.4f} | **{k['co2']:,.2f}** | **{k['co2'] / 1000:,.2f}** |

ต่อเที่ยว = {k['co2']:,.2f} ÷ {k['trips']:,} = **{k['co2_trip']:,.2f} กก.**

**ข้อควรรู้:** ยอดรวมนี้ใช้ดูภาพรวม ถ้ารายงานเฉพาะ Scope 1 ให้ใช้ {k['scope1'] / 1000:,.2f} ตัน

**ต่างจากรายงานฉบับที่ส่ง:** รายงานใช้ EF 2.7406 (อบก. ฉบับ เม.ย. 2565 ดีเซล ไม่แยก Biogenic)
ระบบปรับเป็นค่าของน้ำมัน B7 ฉบับ ก.พ. 2569 ให้ตรงกับน้ำมันที่ใช้และช่วงเวลาของข้อมูล
""", "good")
c = st.columns(3)
kpi(c[0], "co2km", "📏 ต่อกิโลเมตร", num(k["co2_km"], 3, " กก. CO₂e"), "ใช้เทียบประสิทธิภาพ", f"""
**สูตร:** CO₂e ต่อกิโลเมตร = ปริมาณการปล่อยรวม (Scope 1 + Biogenic) ÷ ระยะทางรวม
= {k['co2']:,.2f} ÷ {k['km']:,.2f} = **{k['co2_km']:,.3f} กก./กม.**

ค่านี้เท่ากับ {ef:.4f} ÷ {p['km_per_l']:g} ทุกเดือน เพราะใช้อัตราสิ้นเปลืองคงที่
""", "good")

with st.expander("ดูแนวโน้มรายเดือน และศักยภาพลดการปล่อย (ทั้งบริษัท)"):
  m = calc.monthly(t, o, p)
  x = m["Year_Month"].map(th_month)
  fig = go.Figure()
  fig.add_bar(x=x, y=m["co2"] / 1000, name="Scope 1 + Biogenic (ตัน)", marker_color=COLORS["good"])
  fig.add_bar(x=x, y=m["reduction"] / 1000, name="ศักยภาพลด (ตัน)", marker_color=COLORS["muted"])
  fig.update_layout(barmode="group", height=320, yaxis_title="ตัน CO₂e", legend=dict(orientation="h", y=1.15), **PLOT)
  st.plotly_chart(fig, width="stretch")
  st.caption(f"ศักยภาพลดการปล่อย = ระยะเกินแผน ÷ {p['km_per_l']:g} × {ef:.4f} (Scope 1 + Biogenic) · การประเมินเบื้องต้น ไม่ใช่คาร์บอนเครดิต (ไม่ได้ขึ้นทะเบียน T-VER)")
