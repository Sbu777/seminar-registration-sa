import streamlit as st
import requests
import csv, io

URL = st.secrets["SUPABASE_URL"]
KEY = st.secrets["SUPABASE_KEY"]
ADMIN_PW = st.secrets["ADMIN_PASSWORD"]
H = {"apikey": KEY, "Authorization": f"Bearer {KEY}", "Content-Type": "application/json", "Prefer": "return=representation"}

def get(t, q="select=*"):
    try:
        r = requests.get(f"{URL}/rest/v1/{t}?{q}", headers=H, timeout=15)
        j = r.json()
        return j if isinstance(j, list) else []
    except:
        return []

def post(t, d):
    try:
        r = requests.post(f"{URL}/rest/v1/{t}", headers=H, json=d, timeout=15)
        if r.status_code in [200, 201]:
            return True
        else:
            st.warning(f"Supabase says: {r.status_code} - {r.text[:300]}")
            return False
    except Exception as e:
        st.warning(f"Error: {e}")
        return False

st.set_page_config(page_title="Seminar Registration", page_icon="📝")

# LOAD SETTINGS FROM ADMIN
settings = get("seminar_settings", "select=*&id=eq.1")
if settings:
    S_DATE = settings[0].get("seminar_date") or "Saturday 12 Dec 2026"
    S_VENUE = settings[0].get("seminar_venue") or "Insika High School, Tjakastad"
    S_TIME = settings[0].get("seminar_time") or "10:00 AM - 12:00 PM"
else:
    S_DATE, S_VENUE, S_TIME = "Saturday 12 Dec 2026", "Insika High School, Tjakastad", "10:00 AM - 12:00 PM"

TOTAL_SEATS = 50

st.title("🔥 BUSINESS SYSTEMS SEMINAR")
st.subheader("By Sbusiso Malambe")
st.success("🎉 FREE ENTRY + 1 MONTH FREE TRIAL! Come, learn, try for 1 MONTH FREE, then pay R199 only if you love it!")
st.info("TavernPro SA | StationeryPro SA | SpazaPro SA — Stock, Staff, Sales & Slips on your phone.")
st.warning("🚨 ONLY 50 SEATS AVAILABLE! REGISTER FIRST - REGISTER FAST! If you don't register, you might not get a seat!")
st.caption("WhatsApp: 0761156354 | © 2026 Sbusiso Malambe")

regs = get("seminar_registrations", "select=*&order=created_at.desc")
seats_left = max(0, TOTAL_SEATS - len(regs))

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Registered", len(regs))
c2.metric("Seats Left", seats_left)
c3.metric("Total Seats", TOTAL_SEATS)
c4.metric("Seminar Date", S_DATE)

if seats_left <= 0:
    st.error("❌ SORRY - ALL 50 SEATS ARE FULL! WhatsApp 0761156354 to join waiting list.")
elif seats_left <= 10:
    st.error(f"⚠️ HURRY! Only {seats_left} seats left!")

if "admin" not in st.session_state:
    st.session_state.admin = False

menu = st.sidebar.selectbox("Menu", ["Register Now", "Admin - View Registrations"])
st.sidebar.caption("© 2026 Sbusiso Malambe")

if menu == "Register Now":
    st.header("📝 Register Now - FREE")
    st.write(f"**📅 Date:** {S_DATE}")
    st.write(f"**📍 Venue:** {S_VENUE}")
    st.write(f"**⏰ Time:** {S_TIME}")
    st.write(f"**🪑 Seats Left:** {seats_left} / {TOTAL_SEATS} - Register FAST!")
    st.write("**Bring:** Your Phone. No money needed today!")
    st.write("**For:** Tavern / Shebeen, Stationery Shop, Spaza Shop AND People Who Wish To Start A Business - Beginners Welcome!")

    name = st.text_input("Full Name *")
    phone = st.text_input("WhatsApp Number * - e.g. 0761156354")
    business = st.selectbox("What business do you have?", ["Tavern / Shebeen", "Stationery Shop", "Spaza Shop", "I want to start a business", "Other"])
    system = st.multiselect("Which system do you want?", ["TavernPro SA", "StationeryPro SA", "SpazaPro SA", "All 3"])
    location = st.text_input("Where are you from? - e.g. Tjakastad, Bushbuckridge, Badplaas, Acornhoek, Matsulu")
    paid_status = st.radio("What do you want?", ["FREE Trial - 1 MONTH FREE after seminar", "I want to pay R199 now", "I will decide after seminar"])
    agree = st.checkbox("I want to attend the seminar")

    if st.button("✅ REGISTER ME NOW - FREE", type="primary"):
        if seats_left <= 0:
            st.error("Sorry, all 50 seats are full! WhatsApp 0761156354 for waiting list.")
        elif not name or not phone:
            st.error("Please fill Name + WhatsApp Number!")
        elif not agree:
            st.error("Please tick 'I want to attend'")
        else:
            ok = post("seminar_registrations", {"full_name": name, "phone": phone, "business_type": business, "system_wanted": ", ".join(system) if system else "Not selected", "location": location, "paid_status": paid_status})
            if ok:
                st.success(f"Sharp Sharp {name}! You are REGISTERED! 🎉")
                st.balloons()
                st.info(f"See you on {S_DATE} at {S_VENUE} - {S_TIME}. You get 1 MONTH FREE TRIAL after seminar. If you love it, pay R199 to WhatsApp 0761156354. Ref: {name} - Seminar")
            else:
                st.error("Failed - Check Supabase table!")

if menu == "Admin - View Registrations":
    st.header("👑 Admin - Boss Control")
    pw = st.text_input("Admin Password", type="password")
    if st.button("Login Admin"):
        if pw == ADMIN_PW:
            st.session_state.admin = True
            st.rerun()
        else:
            st.error("Wrong password")

    if st.session_state.admin:
        st.subheader("⚙️ CHANGE DATE & VENUE - Here, No Code!")
        st.write(f"Current: {S_DATE} | {S_VENUE} | {S_TIME}")
        new_date = st.text_input("New Date", value=S_DATE)
        new_venue = st.text_input("New Venue", value=S_VENUE)
        new_time = st.text_input("New Time", value=S_TIME)
        if st.button("💾 SAVE New Date & Venue", type="primary"):
            try:
                up_h = {**H, "Prefer": "resolution=merge-duplicates,return=representation"}
                r = requests.post(f"{URL}/rest/v1/seminar_settings", headers=up_h, json={"id": 1, "seminar_date": new_date, "seminar_venue": new_venue, "seminar_time": new_time}, timeout=15)
                if r.status_code in [200, 201]:
                    st.success("Saved! Everyone will see new date & venue now!")
                    st.rerun()
                else:
                    st.error(f"Still failed: {r.status_code} - {r.text[:400]}")
            except Exception as e:
                st.error(f"Error: {e}")

        st.divider()
        st.subheader(f"All Registrations: {len(regs)} / {TOTAL_SEATS} - Seats Left: {seats_left}")
        for r in regs:
            st.write(f"**{r.get('full_name')}** | {r.get('phone')} | {r.get('business_type')} | {r.get('system_wanted')} | {r.get('location')} | {r.get('paid_status')}")
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["Name", "Phone", "Business", "System", "Location", "Paid", "Date"])
        for r in regs:
            w.writerow([r.get("full_name"), r.get("phone"), r.get("business_type"), r.get("system_wanted"), r.get("location"), r.get("paid_status"), r.get("created_at")])
        st.download_button("Download All CSV", data=buf.getvalue(), file_name="seminar_registrations.csv", mime="text/csv")

st.caption("© 2026 Sbusiso Malambe | WhatsApp 0761156354 | 1 MONTH FREE TRIAL")
