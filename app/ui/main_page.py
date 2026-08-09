import streamlit as st
import json
from app.database.db_setup import create_tables
from app.repositories.interview_repository import (
    save_user, get_all_users, save_session,
    save_question, save_answer, get_user_sessions, get_session_details
)
from app.services.ai_service import (
    generate_technical_questions, generate_hr_questions,
    generate_coding_questions, evaluate_answer, generate_performance_analysis
)

def main():
    create_tables()
    st.set_page_config(page_title="AI Interview Assistant", page_icon="🎯", layout="wide")
    st.title("🎯 AI Interview Preparation Assistant")
    st.markdown("Prepare for your dream job with AI-powered mock interviews!")

    # Existing user select cheyyi sidebar lo
    st.sidebar.markdown("---")
    users = get_all_users()
    if users:
        user_options = ["Select Profile"] + [f"{u[0]}: {u[1]} - {u[2]}" for u in users]
        selected_user = st.sidebar.selectbox("👤 Load Existing Profile", user_options)
        if selected_user != "Select Profile":
            uid = int(selected_user.split(":")[0])
            for u in users:
                if u[0] == uid:
                    st.session_state['user_id'] = u[0]
                    st.session_state['user_name'] = u[1]
                    st.session_state['target_role'] = u[2]
                    st.session_state['experience'] = u[3]
                    st.session_state['skills'] = u[4]

    menu = st.sidebar.selectbox("Select Feature", [
        "👤 User Profile",
        "💻 Technical Questions",
        "🤝 HR Questions",
        "👨‍💻 Coding Questions",
        "🎤 Mock Interview",
        "📊 Performance Dashboard",
        "📈 Progress Tracking"
    ])

    # ================================
    # USER PROFILE
    # ================================
    if menu == "👤 User Profile":
        st.subheader("👤 Create Your Profile")
        name = st.text_input("Your Name")
        target_role = st.selectbox("Target Role", [
            "Python Developer", "Java Developer", "Android Developer",
            "Web Developer", "Data Analyst", "DevOps Engineer"
        ])
        experience = st.selectbox("Experience Level", [
            "0-2 Years (Fresher)", "2-5 Years (Mid)", "5+ Years (Senior)"
        ])
        skills = st.text_input("Your Skills (comma separated)", "Python, SQL, Django")

        if st.button("Save Profile"):
            if name and skills:
                skills_list = [s.strip() for s in skills.split(",")]
                user_id = save_user(name, target_role, experience, skills_list)
                st.success(f"✅ Profile saved! Your ID: {user_id}")
                st.session_state['user_id'] = user_id
                st.session_state['user_name'] = name
                st.session_state['target_role'] = target_role
                st.session_state['experience'] = experience
                st.session_state['skills'] = skills
            else:
                st.error("Please fill all fields!")

    # ================================
    # TECHNICAL QUESTIONS
    # ================================
    elif menu == "💻 Technical Questions":
        st.subheader("💻 Technical Question Generator")
        role = st.text_input("Target Role", value=st.session_state.get('target_role', 'Python Developer'))
        experience = st.text_input("Experience", value=st.session_state.get('experience', '0-2 Years'))
        skills = st.text_input("Skills", value=st.session_state.get('skills', 'Python, SQL'))

        if st.button("Generate Questions"):
            with st.spinner("Generating questions..."):
                try:
                    raw = generate_technical_questions(role, experience, skills)
                    clean = raw.replace("```json", "").replace("```", "").strip()
                    result = json.loads(clean)
                    for i, q in enumerate(result['questions'], 1):
                        st.write(f"**Q{i}:** {q['question']}")
                        st.divider()
                except Exception as e:
                    st.error(f"Error: {e}")

    # ================================
    # HR QUESTIONS
    # ================================
    elif menu == "🤝 HR Questions":
        st.subheader("🤝 HR Question Generator")
        if st.button("Generate HR Questions"):
            with st.spinner("Generating HR questions..."):
                try:
                    raw = generate_hr_questions()
                    clean = raw.replace("```json", "").replace("```", "").strip()
                    result = json.loads(clean)
                    for i, q in enumerate(result['questions'], 1):
                        st.write(f"**Q{i}:** {q['question']}")
                        st.divider()
                except Exception as e:
                    st.error(f"Error: {e}")

    # ================================
    # CODING QUESTIONS
    # ================================
    elif menu == "👨‍💻 Coding Questions":
        st.subheader("👨‍💻 Coding Question Generator")
        role = st.text_input("Role", value=st.session_state.get('target_role', 'Python Developer'))
        difficulty = st.selectbox("Difficulty", ["easy", "medium", "hard"])

        if st.button("Generate Coding Questions"):
            with st.spinner("Generating..."):
                try:
                    raw = generate_coding_questions(role, difficulty)
                    clean = raw.replace("```json", "").replace("```", "").strip()
                    result = json.loads(clean)
                    for i, q in enumerate(result['questions'], 1):
                        st.write(f"**Q{i}:** {q['question']}")
                        st.divider()
                except Exception as e:
                    st.error(f"Error: {e}")

    elif menu == "🎤 Mock Interview":
        st.subheader("🎤 Mock Interview Session")

        if 'mock_questions' not in st.session_state:
            st.session_state['mock_questions'] = []
            st.session_state['mock_answers'] = []
            st.session_state['mock_scores'] = []
            st.session_state['current_q'] = 0
            st.session_state['interview_active'] = False
            st.session_state['tab_switched'] = False

        role = st.text_input("Role", value=st.session_state.get('target_role', 'Python Developer'))
        qtype = st.selectbox("Question Type", ["Technical", "HR"])

        if st.button("Start New Interview"):
            with st.spinner("Preparing questions..."):
                try:
                    if qtype == "Technical":
                        raw = generate_technical_questions(role, "0-2 Years", role)
                    else:
                        raw = generate_hr_questions()
                    clean = raw.replace("```json", "").replace("```", "").strip()
                    result = json.loads(clean)
                    st.session_state['mock_questions'] = [q['question'] for q in result['questions']]
                    st.session_state['mock_answers'] = []
                    st.session_state['mock_scores'] = []
                    st.session_state['current_q'] = 0
                    st.session_state['interview_active'] = True
                    st.session_state['mock_qtype'] = qtype
                    st.session_state['tab_switched'] = False
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

        # Check tab switch from query params
        params = st.query_params
        if params.get("tab_switched") == "true":
            st.session_state['tab_switched'] = True
            st.query_params.clear()

        # Interview cancelled due to tab switch
        if st.session_state.get('tab_switched') and st.session_state.get('interview_active'):
            st.session_state['interview_active'] = False
            st.session_state['mock_questions'] = []
            st.session_state['current_q'] = 0
            st.session_state['tab_switched'] = False
            st.error("❌ Interview Cancelled! Tab switching detected!")
            st.stop()

        if st.session_state.get('interview_active') and st.session_state['mock_questions']:
            current = st.session_state['current_q']
            questions = st.session_state['mock_questions']

            if current < len(questions):
                st.progress((current) / len(questions))
                st.info(f"**Question {current+1}/{len(questions)}:** {questions[current]}")

                # Timer + Tab switch — auto cancel and auto next
                tab_switch_url = "?tab_switched=true"
                st.components.v1.html(f"""
                    <script>
                    // Tab switch — redirect to cancel URL
                    document.addEventListener('visibilitychange', function() {{
                        if (document.hidden) {{
                            // Tab switch detect chesindi — cancel cheyyi
                            window.parent.location.href = window.parent.location.pathname + '{tab_switch_url}';
                        }}
                    }});

                    // Timer — 90 seconds
                    let timeLeft = 90;
                    let timerInterval = setInterval(function() {{
                        timeLeft--;
                        let timerEl = document.getElementById('timer');
                        if(timerEl) {{
                            timerEl.innerHTML = '⏱️ Time Remaining: ' + timeLeft + 's';
                            if (timeLeft <= 10) {{
                                timerEl.style.color = 'red';
                                timerEl.style.fontSize = '26px';
                            }} else if (timeLeft <= 30) {{
                                timerEl.style.color = 'orange';
                            }}
                            if (timeLeft <= 0) {{
                                clearInterval(timerInterval);
                                timerEl.innerHTML = '⏰ Time Up! Moving to next question...';
                                timerEl.style.color = 'red';
                                // Time up — next question ki vellu
                                setTimeout(function() {{
                                    window.parent.location.href = window.parent.location.pathname + '?time_up=true';
                                }}, 2000);
                            }}
                        }}
                    }}, 1000);
                    </script>
                    <div id="timer" style="font-size:22px; font-weight:bold; color:green; padding:10px; background:#f0f2f6; border-radius:8px;">
                        ⏱️ Time Remaining: 90s
                    </div>
                """, height=70)

                # Time up check
                if params.get("time_up") == "true":
                    st.query_params.clear()
                    st.session_state['mock_answers'].append("No answer — Time Up!")
                    st.session_state['mock_scores'].append(0)
                    st.session_state['current_q'] += 1
                    st.rerun()

                answer = st.text_area("Your Answer", key=f"answer_{current}")

                if st.button("Submit Answer"):
                    if not answer.strip():
                        st.warning("⚠️ Please type your answer before submitting!")
                    else:
                        with st.spinner("Evaluating your answer..."):
                            try:
                                raw = evaluate_answer(questions[current], answer, st.session_state['mock_qtype'])
                                clean = raw.replace("```json", "").replace("```", "").strip()
                                eval_result = json.loads(clean)
                                st.session_state['mock_answers'].append(answer)
                                st.session_state['mock_scores'].append(eval_result['score'])
                                st.session_state['current_q'] += 1
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error: {e}")
            else:
                st.success("🎉 Mock Interview Complete!")
                st.session_state['interview_active'] = False
                if st.session_state['mock_scores']:
                    avg = sum(st.session_state['mock_scores']) / len(st.session_state['mock_scores'])
                    st.metric("Average Score", f"{avg:.1f}/10")
                    st.session_state['final_scores'] = st.session_state['mock_scores']
                    st.session_state['final_questions'] = st.session_state['mock_questions']
                    st.session_state['final_answers'] = st.session_state['mock_answers']

    # ================================
    # PERFORMANCE DASHBOARD
    # ================================
    elif menu == "📊 Performance Dashboard":
        st.subheader("📊 Performance Dashboard")

        if st.session_state.get('final_scores'):
            scores = st.session_state['final_scores']
            questions = st.session_state['final_questions']
            answers = st.session_state['final_answers']

            avg_score = sum(scores) / len(scores)
            st.metric("Overall Score", f"{avg_score:.1f}/10")

            with st.spinner("Analyzing performance..."):
                try:
                    raw = generate_performance_analysis(scores, questions, answers)
                    clean = raw.replace("```json", "").replace("```", "").strip()
                    result = json.loads(clean)

                    col1, col2 = st.columns(2)
                    with col1:
                        st.success("💪 Strong Areas")
                        for area in result['strong_areas']:
                            st.write(f"✅ {area}")
                    with col2:
                        st.error("📈 Weak Areas")
                        for area in result['weak_areas']:
                            st.write(f"❌ {area}")

                    st.subheader("💡 Improvement Suggestions")
                    for s in result['improvement_suggestions']:
                        st.write(f"• {s}")

                    st.info(f"**Summary:** {result['summary']}")
                except Exception as e:
                    st.error(f"Error: {e}")
        else:
            st.info("Complete a Mock Interview first to see your performance!")

    # ================================
    # PROGRESS TRACKING
    # ================================
    elif menu == "📈 Progress Tracking":
        st.subheader("📈 Progress Tracking")
        users = get_all_users()
        if users:
            for user in users:
                st.write(f"👤 **{user[1]}** — {user[2]} — {user[3]}")
        else:
            st.info("No profiles yet! Create a profile first.")