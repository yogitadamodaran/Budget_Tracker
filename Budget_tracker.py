import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Setup session state
if "expenses" not in st.session_state:
    st.session_state.expenses = []

st.set_page_config(page_title="Budget Calculator", layout="wide", page_icon="💰")

# CSS for main page, sidebar, and headings
st.markdown("""
    <style>
        /* Main page background */
        .main {
            background-color: #f0f4f8;
            padding: 10px;
        }

        /* Sidebar pastel background */
            [data-testid="stSidebar"] {
            background-color: #ffecd1;  
            color: #1b1b2f;             
        }

        /* Sidebar headers and subheaders */
            [data-testid="stSidebar"] h2, 
            [data-testid="stSidebar"] h3 {
            color: #1b1b2f;             /* dark text */
        }

        /* Sidebar input labels (number_input, selectbox) */
            [data-testid="stSidebar"] label {
            color: #1b1b2f;
            font-weight: 600;
        }

        /* Sidebar buttons */
            [data-testid="stSidebar"] .stButton>button {
            background-color: #1abc9c;  /* teal button */
            color: white;
        }
        /* Heading style */
        .title-style {
            font-size: 50px;
            font-weight: bold;
            background: linear-gradient(90deg, #00695c, #26a69a);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-align: center;
            margin-bottom: 20px;
        }

        /* Cards */
        .card {
            background-color: #ffffff;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 8px 16px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }

        h2, h3 {
            color: #1b1b2f;
        }

        /* Metrics style */
        .stMetric > div {
            padding: 10px 20px;
            border-radius: 12px;
            background: linear-gradient(135deg, #6a11cb, #2575fc);
            color: white;
        }
    </style>
""", unsafe_allow_html=True)

# Title with gradient style
st.markdown('<h1 class="title-style"> 💰 Smart Budget Tracker 💰 </h1>', unsafe_allow_html=True)
st.markdown("Track your **income, expenses, and savings** with clear insights & vibrant visuals.")

categories = ["House expenses", "Transportation", "Education", "Bills", "Entertainment", "Investments", "Others"]

# Sidebar input
st.sidebar.header("⚙️ Setup")
income = st.sidebar.number_input("💵 Monthly Income", min_value=0.0, format="%.2f")
if "income" not in st.session_state:
    st.session_state.income = income
else: 
    if income > 0:
        st.session_state.income = income

st.sidebar.subheader("📊 Set Monthly Budgets")
budgets = {cat: st.sidebar.number_input(f"{cat}", min_value=0.0, value=5000.0, format="%.2f") for cat in categories}

st.markdown("### ➕ Add New Expense")
with st.form("expense_form", clear_on_submit=True):
    col1, col2, col3 = st.columns(3)
    with col1: 
        expense_name = st.text_input("Expense name")
    with col2:
        expense_amount = st.number_input("Amount (₹)", min_value=0.0, format="%.2f")
    with col3:
        expense_category = st.selectbox("Category", categories)
    
    submitted = st.form_submit_button("Add Expense")
    if submitted:
        st.session_state.expenses.append({
            "name": expense_name,
            "amount": expense_amount,
            "category": expense_category
        })
        st.success(f"✅ Added {expense_name} - ₹{expense_amount} under {expense_category}")

if st.session_state.expenses:
    df = pd.DataFrame(st.session_state.expenses)

    # Layout split into 2 sections
    col1, col2 = st.columns(2)

    # 📋 Expense Table
    with col1:
        st.markdown("### 📋 All Expenses")
        st.dataframe(df, use_container_width=True, height=300)

    # 💵 Totals
    with col2:
        total = df['amount'].sum()
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("💵 Summary")
        st.metric("Total Expenses", f"₹{total:.2f}")
        st.metric("Remaining Income", f"₹{st.session_state.income - total:.2f}")
        st.markdown('</div>', unsafe_allow_html=True)

    # Category Breakdown
    category_totals = df.groupby('category')['amount'].sum()

    st.markdown("---")
    st.subheader("🚨 Budget Alerts")
    for cat, spent in category_totals.items():
        budget = budgets.get(cat, 0)
        if budget > 0:
            percent = (spent / budget) * 100
            if percent >= 100:
                st.error(f"❌ {cat}: Over Budget! Spent ₹{spent} / ₹{budget}")
            elif percent >= 80:
                st.warning(f"⚠️ {cat}: {percent:.1f}% of budget used (₹{spent} / ₹{budget})")
            else:
                st.info(f"✅ {cat}: Within budget (₹{spent} / ₹{budget})")


    st.markdown("---")
    if st.session_state.income > 0:
        income_val = st.session_state.income
        expenses_val = total
        savings_val = income_val - expenses_val
        percent_spent = (expenses_val / income_val) * 100 if income_val > 0 else 0

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Income", f"₹{income_val:.2f}")
        col2.metric("Total Expenses", f"₹{expenses_val:.2f}")
        col3.metric("Savings Left", f"₹{savings_val:.2f}")

        if percent_spent >= 90:
            st.error(f"⚠️ You’ve spent {percent_spent:.1f}% of your income!")
        elif percent_spent >= 70:
            st.warning(f"⚠️ You’ve spent {percent_spent:.1f}% of your income.")
        else:
            st.success(f"✅ You’ve spent only {percent_spent:.1f}% of your income. Good job!")

    st.markdown("---")
    st.subheader("📈 Visual Insights")

    col1, col2 = st.columns(2)

    # Pie chart: Category distribution
    with col1:
        st.write("### Spending Distribution by Category")
        fig1, ax1 = plt.subplots()
        category_totals.plot(kind='pie', autopct='%1.1f%%', ax=ax1, cmap="Set3")
        ax1.set_ylabel("")
        st.pyplot(fig1)

    # Bar chart: Category totals
    with col2:
        st.write("### Spending by Category")
        fig2, ax2 = plt.subplots()
        category_totals.plot(kind='bar', color="skyblue", ax=ax2)
        ax2.set_ylabel("₹ Spent")
        st.pyplot(fig2)

    # Pie chart: Income vs Expenses
    st.write("### 💰 Income vs Expenses")
    if savings_val < 0:
        st.error("⚠️ Expenses have exceeded your income! No savings left.")
        fig3, ax3 = plt.subplots()
        ax3.pie([expenses_val], labels=["Expenses"],
                autopct='%1.1f%%', colors=["#ff9999"])
        st.pyplot(fig3)
    else:
        fig3, ax3 = plt.subplots()
        ax3.pie([expenses_val, savings_val], labels=["Expenses", "Savings"],
                autopct='%1.1f%%', colors=["#ff9999", "#99ff99"])
        st.pyplot(fig3)

    # Save CSV
    if st.button("💾 Save Expenses to CSV"):
        df.to_csv("expenses.csv", index=False)
        st.success("✅ Expenses saved to expenses.csv")
else:
    st.info("ℹ️ Add some expenses to see reports and visualizations.")
