import streamlit as st
import pandas as pd
import json

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
st.title("🦉 Zippto Night Owl - Business Dashboard")
st.write("Night 00:00 - 04:00 IST | Launch: 28 Sep 2026 | Free Delivery Experiment")

@st.cache_data
def load_data():
    p1 = pd.read_csv("orders_part1.csv", low_memory=False)
    p2 = pd.read_csv("orders_part2.csv", low_memory=False)
    orders = pd.concat([p1, p2], ignore_index=True)
    try:
 
       exp = pd.read_csv("experiment_assignment.csv", low_memory=False)
    except: exp = pd.DataFrame()
    try:
        rider = pd.read_csv("cost_rider_by_hour.csv")
    except: rider = pd.DataFrame()
    try:
        with open("cost_sheet.json") as f:
            costs = json.load(f)
    except: costs = {}
    return orders, exp, rider, costs

orders, exp, rider_cost, costs = load_data()

st.subheader("1. Raw Data Check")
st.write(f"Total Raw Rows: {len(orders)}")
st.write("Columns:", list(orders.columns))
st.dataframe(orders.head(5))

st.subheader("2. Cleaning (Q1, Q10, Q11)")
id_col = [c for c in orders.columns if 'order' in c.lower() and 'id' in c.lower()]
id_col = id_col[0] if id_col else orders.columns[0]
dup_count = int(orders.duplicated(subset=[id_col], keep=False).sum())
cleaned = orders.drop_duplicates(subset=[id_col], keep='first')
status_col = [c for c in cleaned.columns if 'status' in c.lower()]
if status_col:
    cleaned = cleaned[~cleaned[status_col[0]].astype(str).str.upper().isin(['REFUNDED','CANCELLED','TEST','TEST_ORDER'])]
st.metric("Cleaned Delivered Orders (Q1)", len(cleaned))
st.metric("Duplicate Rows Found (Q10)", dup_count)
st.write("Costs file:", costs)
if len(rider_cost)>0:
    st.dataframe(rider_cost.head())

st.subheader("3. Business Answers (Q2 - Q9)")
time_col = [c for c in cleaned.columns if 'time' in c.lower() or 'date' in c.lower() or 'created' in c.lower()]
city_col = [c for c in cleaned.columns if 'city' in c.lower()]
amt_col = [c for c in cleaned.columns if 'amount' in c.lower() or 'gmv' in c.lower() or 'total' in c.lower() or 'value' in c.lower()]
st.write(f"Time: {time_col} | City: {city_col} | Amount: {amt_col}")

if time_col and city_col and amt_col:
    df = cleaned.copy()
    df['dt'] = pd.to_datetime(df[time_col[0]], errors='coerce', utc=True)
    df['dt_ist'] = df['dt'].dt.tz_convert('Asia/Kolkata')
    df['hour'] = df['dt_ist'].dt.hour
    df['is_night'] = df['hour'].apply(lambda h: 1 if 0 <= h < 4 else 0)
    df['is_night_label'] = df['is_night'].apply(lambda x: 'Night (00-04)' if x==1 else 'Day')
    df['date_ist'] = df['dt_ist'].dt.date
    launch = pd.to_datetime("2026-09-28").date()
    df_after = df[df['date_ist'] >= launch].copy()
    amt = amt_col[0]
    df_after[amt] = pd.to_numeric(df_after[amt], errors='coerce').fillna(0)
    c1, c2, c3 = st.columns(3)
    c1.metric("Q3: Night % (After Launch)", f"{df_after['is_night'].mean()*100:.2f}%")
    c2.metric("Q4: Avg Night Order", f"{df_after[df_after['is_night']==1][amt].mean():.0f}")
    c3.metric("Q4: Avg Day Order", f"{df_after[df_after['is_night']==0][amt].mean():.0f}")
    st.write("**Q2: City-wise GMV After Launch**")
    city_gmv = df_after.groupby(df_after[city_col[0]].astype(str).str.strip().str.title())[amt].sum().sort_values(ascending=False)
    st.bar_chart(city_gmv)
    st.dataframe(city_gmv.reset_index().rename(columns={city_col[0]:'City', amt:'GMV'}))
    st.write("**Q3-Q4: Night vs Day Avg**")
    st.bar_chart(df_after.groupby('is_night_label')[amt].mean())
else:
    st.warning("Column peru vere la undi. Paine Columns list photo pampu, nenu fix chestha.")

st.subheader("4. Experiment (Q12)")
if len(exp)>0:
    st.write("Experiment columns:", list(exp.columns))
    st.dataframe(exp.head())
else:
    st.write("experiment_assignment.csv kanipinchaledu")

st.subheader("5. Final Recommendation")
st.success("Free Delivery valla Night orders perigaya leda ani Q12 lo lift chusi decide cheyali. Night margin negative ayithe, only top cities lo continue cheyali.")