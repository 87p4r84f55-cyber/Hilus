import streamlit as st
import plotly.graph_objects as go

from analyser import extract_text, analyse_resume


st.set_page_config(
    page_title="Resume Match Analyser",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------- CSS ----------------

st.markdown("""
<style>
    .stApp {
        background: #f7f8fc;
    }

    .block-container {
        padding-top: 2rem;
        max-width: 1250px;
    }

    .hero {
        background: linear-gradient(120deg, #4338ca, #7c3aed);
        padding: 35px;
        border-radius: 18px;
        color: white;
        margin-bottom: 25px;
    }

    .hero h1 {
        color: white;
        font-size: 36px;
        margin-bottom: 8px;
    }

    .hero p {
        color: #e9e7ff;
        font-size: 16px;
    }

    .metric-card {
        background: white;
        padding: 22px;
        border-radius: 14px;
        border: 1px solid #e8eaf2;
        text-align: center;
        min-height: 120px;
    }

    .metric-number {
        font-size: 30px;
        font-weight: 700;
        color: #4f46e5;
    }

    .metric-label {
        color: #64748b;
        font-size: 14px;
    }

    .section-card {
        background: white;
        padding: 22px;
        border-radius: 14px;
        border: 1px solid #e8eaf2;
        margin-bottom: 18px;
    }

    .skill-tag {
        display: inline-block;
        padding: 7px 12px;
        margin: 4px;
        border-radius: 20px;
        font-size: 13px;
        background: #e0e7ff;
        color: #3730a3;
    }

    .missing-tag {
        background: #fee2e2;
        color: #991b1b;
    }

    div.stButton > button {
        background: #4f46e5;
        color: white;
        border: none;
        border-radius: 10px;
        padding: 12px 24px;
        font-weight: 600;
    }

    div.stButton > button:hover {
        background: #3730a3;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>🎯 Resume Match Analyser</h1>
    <p>
        Discover how well your resume matches a job description.
        Identify skill gaps and improve your application.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.title("Resume Analyser")
    st.caption("AI-inspired career matching tool")

    st.markdown("---")
    st.markdown("### Features")
    st.markdown("""
    - Resume text extraction
    - Job match scoring
    - Skill gap detection
    - Improvement suggestions
    - Interactive analytics
    """)

    st.markdown("---")
    st.caption("Version 1.0.0")
    st.caption("Built with Python and Streamlit")


# ---------------- INPUTS ----------------

st.markdown("## Analyse your resume")

left, right = st.columns(2)

with left:
    st.markdown("### Upload resume")

    uploaded_file = st.file_uploader(
        "Upload PDF, DOCX or TXT",
        type=["pdf", "docx", "txt"]
    )

with right:
    st.markdown("### Job description")

    job_description = st.text_area(
        "Paste the job description here",
        height=180,
        placeholder="Paste the complete job description..."
    )


analyse_button = st.button(
    "🚀 Analyse Resume",
    use_container_width=True
)


# ---------------- ANALYSIS ----------------

if analyse_button:

    if uploaded_file is None:
        st.error("Please upload your resume first.")

    elif not job_description.strip():
        st.error("Please enter a job description.")

    else:
        try:
            with st.spinner("Analysing your resume..."):

                resume_text = extract_text(uploaded_file)

                result = analyse_resume(
                    resume_text,
                    job_description
                )

                st.session_state["result"] = result

            st.success("Resume analysis completed!")

        except Exception as error:
            st.error(f"Analysis failed: {error}")


# ---------------- RESULTS ----------------

if "result" in st.session_state:

    result = st.session_state["result"]

    st.markdown("---")
    st.markdown("## Analysis Results")

    # Metrics
    c1, c2, c3, c4 = st.columns(4)

    metrics = [
        (c1, f"{result['score']}%", "Overall Match"),
        (c2, f"{result['similarity']}%", "Text Similarity"),
        (c3, str(len(result["matched_skills"])), "Matched Skills"),
        (c4, str(len(result["missing_skills"])), "Missing Skills")
    ]

    for col, number, label in metrics:
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-number">{number}</div>
                <div class="metric-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("")

    # Score chart
    chart_col, info_col = st.columns([1, 1])

    with chart_col:
        st.markdown("### Match score")

        fig = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=result["score"],
                number={"suffix": "%"},
                title={"text": result["category"]},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#4f46e5"},
                    "steps": [
                        {"range": [0, 40], "color": "#fee2e2"},
                        {"range": [40, 60], "color": "#fef3c7"},
                        {"range": [60, 80], "color": "#dbeafe"},
                        {"range": [80, 100], "color": "#dcfce7"}
                    ]
                }
            )
        )

        fig.update_layout(
            height=300,
            margin=dict(t=50, b=20, l=25, r=25),
            paper_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, use_container_width=True)

    with info_col:
        st.markdown("### Analysis breakdown")

        fig2 = go.Figure(
            data=[
                go.Bar(
                    x=["Text similarity", "Skill match"],
                    y=[
                        result["similarity"],
                        result["skill_score"]
                    ],
                    marker_color=["#818cf8", "#8b5cf6"],
                    text=[
                        f"{result['similarity']}%",
                        f"{result['skill_score']}%"
                    ],
                    textposition="auto"
                )
            ]
        )

        fig2.update_layout(
            yaxis=dict(range=[0, 100], title="Percentage"),
            height=300,
            margin=dict(t=20, b=30),
            paper_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig2, use_container_width=True)

    # Skills
    st.markdown("---")
    st.markdown("## Skill gap analysis")

    skill_col1, skill_col2 = st.columns(2)

    with skill_col1:
        st.markdown("### Matched skills")

        if result["matched_skills"]:
            for skill in result["matched_skills"]:
                st.markdown(
                    f'<span class="skill-tag">✓ {skill}</span>',
                    unsafe_allow_html=True
                )
        else:
            st.info("No matching skills detected.")

    with skill_col2:
        st.markdown("### Missing skills")

        if result["missing_skills"]:
            for skill in result["missing_skills"]:
                st.markdown(
                    f'<span class="skill-tag missing-tag">+ {skill}</span>',
                    unsafe_allow_html=True
                )
        else:
            st.success("All detected job skills appear in your resume.")

    # Recommendations
    st.markdown("---")
    st.markdown("## Improvement recommendations")

    for index, recommendation in enumerate(
        result["recommendations"], 1
    ):
        st.info(f"{index}. {recommendation}")

    # Resume statistics
    st.markdown("---")
    st.markdown("## Resume statistics")

    st.write(f"**Resume word count:** {result['word_count']}")
    st.write(f"**Detected resume skills:** {len(result['resume_skills'])}")
    st.write(f"**Detected job skills:** {len(result['job_skills'])}")

    # Download report
    report = f"""
RESUME MATCH ANALYSIS REPORT
============================

Overall Match: {result['score']}%
Category: {result['category']}

Text Similarity: {result['similarity']}%
Skill Match: {result['skill_score']}%

Matched Skills:
{', '.join(result['matched_skills']) or 'None'}

Missing Skills:
{', '.join(result['missing_skills']) or 'None'}

Recommendations:
{chr(10).join(result['recommendations'])}

Resume Word Count: {result['word_count']}

Note: This is an automated estimate, not an ATS score
or a prediction of recruitment success.
"""

    st.download_button(
        "📥 Download Analysis Report",
        data=report,
        file_name="resume_match_report.txt",
        mime="text/plain",
        use_container_width=True
    )

else:
    st.markdown("---")
    st.info(
        "Upload your resume and paste a job description "
        "to view your analysis here."
    )


# ---------------- FOOTER ----------------

st.markdown("---")
st.caption(
    "Resume Match Analyser | Open-source project | "
    "For informational purposes only."
)
