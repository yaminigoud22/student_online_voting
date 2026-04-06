import streamlit as st
import json, os, hashlib, datetime
import pandas as pd
import matplotlib.pyplot as plt

FILE = "votes.json"

# ---------- SAVE ----------
def save(data):
    with open(FILE, "w") as f:
        json.dump(data, f, indent=4)

# ---------- PASSWORD HASH ----------
def hash_pwd(p):
    return hashlib.sha256(p.encode()).hexdigest()

# ---------- SAFE LOAD ----------
def load():
    if not os.path.exists(FILE):
        data = {
            "users": [],
            "votes": {},
            "candidates": {},
            "candidate_photos": {},
            "voted_users": [],
            "admins": [],
            "election_active": True,
            "deadline": ""
        }
        save(data)
        return data

    try:
        with open(FILE, "r") as f:
            data = json.load(f)
    except:
        data = {}

    # Ensure all keys exist
    data["users"] = data.get("users", [])
    data["votes"] = data.get("votes", {})
    data["candidates"] = data.get("candidates", {})
    data["candidate_photos"] = data.get("candidate_photos", {})
    data["voted_users"] = data.get("voted_users", [])
    data["admins"] = data.get("admins", [])
    data["election_active"] = data.get("election_active", True)
    data["deadline"] = data.get("deadline", "")

    # Default candidates
    if not data["candidates"]:
        data["candidates"] = {
            "CSE": ["Akhil", "Sneha", "Rahul"],
            "ECE": ["Kiran", "Divya", "Manoj"],
            "CSE-AIML": ["Anjali", "Rohit", "Teja"],
            "CSE-DS": ["Varun", "Meghana", "Sai"]
        }

    save(data)
    return data

# ---------- LOAD DATA ----------
data = load()

# ---------- DEFAULT ADMIN ----------
if not data.get("admins"):
    data["admins"].append({
        "username": "admin",
        "password": hash_pwd("admin123")
    })
    save(data)

# ---------- SESSION ----------
if "page" not in st.session_state:
    st.session_state.page = "welcome"

if "user" not in st.session_state:
    st.session_state.user = None

# ---------- STYLE ----------
st.markdown("""
<style>
.stButton>button {
    background:#1e90ff;
    color:white;
    border-radius:8px;
}
</style>
""", unsafe_allow_html=True)

def set_bg(url):
    st.markdown(f"""
    <style>
    .stApp {{
    background-image:url("{url}");
    background-size:cover;
    }}
    </style>
    """, unsafe_allow_html=True)

def go(page):
    st.session_state.page = page
    st.rerun()

# ---------- WELCOME ----------
if st.session_state.page == "welcome":
    set_bg("https://images.unsplash.com/photo-1523580846011-d3a5bc25702b")
    st.markdown("<h1 style='text-align:center;'>🎓 College Voting System</h1>", unsafe_allow_html=True)

    if st.button("Start"):
        go("login")

# ---------- LOGIN ----------
elif st.session_state.page == "login":
    st.title("Login")

    u = st.text_input("Username")
    p = st.text_input("Password", type="password")
    role = st.selectbox("Role", ["Student", "Admin"])

    if st.button("Login"):
        if not u or not p:
            st.warning("Fill all fields")
            st.stop()

        hp = hash_pwd(p)

        if role == "Student":
            for user in data["users"]:
                if user["username"] == u and user["password"] == hp:
                    st.session_state.user = user
                    go("student")
            st.error("Invalid credentials ❌")

        else:
            for a in data["admins"]:
                if a["username"] == u and a["password"] == hp:
                    st.session_state.user = {"username": u}
                    go("admin")
            st.error("Invalid admin ❌")

    if st.button("Register"):
        go("register")

# ---------- REGISTER ----------
elif st.session_state.page == "register":
    st.title("Register")

    role = st.selectbox("Register As", ["Student", "Admin"])
    u = st.text_input("Username")
    p = st.text_input("Password", type="password")

    if role == "Student":
        name = st.text_input("Full Name")
        phone = st.text_input("Contact")
        sid = st.text_input("Student ID")
    else:
        secret = st.text_input("Admin Secret Key", type="password")

    if st.button("Submit"):
        if not u or not p:
            st.warning("Fill all fields")
            st.stop()

        if any(x["username"] == u for x in data["users"]) or \
           any(x["username"] == u for x in data["admins"]):
            st.error("Username exists ❌")
            st.stop()

        if role == "Student":
            if not name or not phone or not sid:
                st.warning("Fill all fields")
                st.stop()

            data["users"].append({
                "username": u,
                "password": hash_pwd(p),
                "name": name,
                "phone": phone,
                "id": sid
            })

        else:
            if secret != "admin@123":
                st.error("Wrong secret key ❌")
                st.stop()

            data["admins"].append({
                "username": u,
                "password": hash_pwd(p)
            })

        save(data)
        st.success("Registered successfully ✅")
        go("login")

# ---------- STUDENT ----------
elif st.session_state.page == "student":
    st.markdown(f"### 👋 Welcome {st.session_state.user.get('name','User')}")

    if not data["election_active"]:
        st.warning("Voting disabled")

    elif st.session_state.user["username"] in data["voted_users"]:
        st.warning("You already voted ❌")

    else:
        dept = st.selectbox("Department", list(data["candidates"].keys()))
        if st.button("Next"):
            st.session_state.dept = dept
            go("vote")

    if st.button("Logout"):
        go("login")

# ---------- VOTE ----------
elif st.session_state.page == "vote":
    dept = st.session_state.get("dept")

    st.title(f"Vote - {dept}")
    cands = data["candidates"].get(dept, [])

    choice = st.radio("Select Candidate", cands)

    if st.button("Confirm Vote"):
        data["votes"][choice] = data["votes"].get(choice, 0) + 1
        data["voted_users"].append(st.session_state.user["username"])
        save(data)
        go("thankyou")

# ---------- THANK YOU ----------
elif st.session_state.page == "thankyou":
    st.success("🙏 Thank You for Voting")

    if st.button("Logout"):
        go("login")

# ---------- ADMIN ----------
elif st.session_state.page == "admin":
    st.title("Admin Dashboard")

    st.write("Students:", len(data["users"]))
    st.write("Votes:", len(data["voted_users"]))

    if data["votes"]:
        names = list(data["votes"].keys())
        vals = list(data["votes"].values())

        fig, ax = plt.subplots()
        ax.bar(names, vals)
        st.pyplot(fig)

        fig2, ax2 = plt.subplots()
        ax2.pie(vals, labels=names, autopct='%1.1f%%')
        st.pyplot(fig2)

        st.success("Winner: " + max(data["votes"], key=data["votes"].get))

    if st.button("Reset Votes"):
        data["votes"] = {}
        data["voted_users"] = []
        save(data)
        st.success("Votes reset ✅")

    if st.button("Logout"):
        go("login")