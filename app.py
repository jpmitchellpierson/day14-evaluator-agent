import streamlit as st
from agent import evaluator_optimizer_loop

st.set_page_config(
    page_title="Evaluator-Optimizer Agent",
    page_icon="🔄",
    layout="wide"
)

st.title("🔄 Evaluator-Optimizer Agent")
st.caption("The generator creates recommendations. The evaluator scores them. The loop repeats until quality meets the bar.")

st.divider()

# --- Sidebar: User Profile ---
with st.sidebar:
    st.header("👤 User Profile")

    name = st.text_input("Name", value="Justin")
    location = st.text_input("Location", value="Durango, Colorado")
    has_kids = st.checkbox("Has Kids", value=True)
    kids_ages = st.text_input("Kids Ages", value="8, 10")
    savings_goal = st.number_input("Monthly Savings Goal ($)", value=500)

    st.divider()

    category = st.selectbox(
        "Savings Category",
        ["Groceries", "Gas", "Kids Activities", "Dining Out", "Shopping", "Entertainment"]
    )

    max_iterations = st.slider("Max Iterations", min_value=1, max_value=5, value=3)

    st.divider()
    st.caption("The evaluator will keep regenerating until score ≥ 7/10 or max iterations reached.")

# --- Main Area ---
user_profile = f"""
Name: {name}
Location: {location}
Has Kids: {has_kids}
Kids Ages: {kids_ages}
Monthly Savings Goal: ${savings_goal}
"""

col1, col2 = st.columns([2, 1])
with col1:
    st.subheader(f"Generate {category} Savings Recommendations")
    st.write(f"**User:** {name} | **Location:** {location} | **Goal:** ${savings_goal}/month")

with col2:
    run_btn = st.button(
        "🚀 Run Evaluator Loop",
        type="primary",
        use_container_width=True
    )

if run_btn:
    st.divider()

    progress_bar = st.progress(0)
    status_text = st.empty()

    all_iterations = []

    with st.spinner("Running evaluator-optimizer loop..."):
        iterations = evaluator_optimizer_loop(
            user_profile,
            location,
            category,
            max_iterations
        )

    progress_bar.progress(100)
    status_text.empty()

    # --- Results ---
    final = iterations[-1]
    passed = final["passed"]
    final_score = final["evaluation"].get("overall_score", 0)

    if passed:
        st.success(f"✅ Quality threshold met in {len(iterations)} iteration(s) — Score: {final_score}/10")
    else:
        st.warning(f"⚠️ Max iterations reached — Best score: {final_score}/10")

    # Show iteration history
    st.subheader("📊 Iteration History")

    for iteration in iterations:
        i = iteration["iteration"]
        eval_data = iteration["evaluation"]
        score = eval_data.get("overall_score", 0)
        passed_iter = iteration["passed"]

        status_icon = "✅" if passed_iter else "❌"
        with st.expander(
            f"{status_icon} Iteration {i} — Score: {score}/10",
            expanded=(i == len(iterations))
        ):
            col1, col2 = st.columns(2)

            with col1:
                st.write("**📝 Generated Recommendations:**")
                st.write(iteration["recommendations"])

            with col2:
                st.write("**🔍 Evaluation:**")

                scores = eval_data.get("scores", {})
                if scores:
                    for criterion, s in scores.items():
                        color = "🟢" if s >= 7 else "🟡" if s >= 5 else "🔴"
                        st.write(f"{color} **{criterion.title()}:** {s}/10")

                st.write(f"**Overall: {score}/10**")

                if eval_data.get("strengths"):
                    st.write(f"**✅ Strengths:** {eval_data['strengths']}")

                if not passed_iter and eval_data.get("feedback"):
                    st.write(f"**💬 Feedback:** {eval_data['feedback']}")

    # Final recommendations
    st.divider()
    st.subheader("🏆 Final Recommendations")
    st.write(final["recommendations"])