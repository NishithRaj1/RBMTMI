"""
Main Streamlit Application - Resume + Mock Test + Mock Interview Platform
"""
import streamlit as st
import os
from database import CareerPlatformDB
from utils import get_user_id, init_database
from config import OPENAI_API_KEY
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import all modules
from create_resume import ResumeCreator
from upload_update_resume import ResumeUpdater
from optimize_resume_jd import ResumeOptimizer
from mock_test import MockTestGenerator
from mock_interview import MockInterviewConductor

# Page configuration
st.set_page_config(
    page_title="Career Preparation Platform",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .feature-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        margin: 1rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .feature-card h3 {
        color: white;
        margin-bottom: 1rem;
    }
    
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
    
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 5px;
        padding: 0.5rem 1rem;
        font-weight: bold;
    }
    
    .stButton > button:hover {
        background: linear-gradient(90deg, #764ba2 0%, #667eea 100%);
        color: white;
    }
</style>
""", unsafe_allow_html=True)

def check_api_key():
    """Check if OpenAI API key is configured"""
    if not OPENAI_API_KEY:
        st.error("""
        ⚠️ **OpenAI API Key Required**
        
        Please set your OpenAI API key in the environment variables or create a `.env` file:
        
        ```
        OPENAI_API_KEY=your_api_key_here
        ```
        
        You can get your API key from: https://platform.openai.com/api-keys
        """)
        return False
    return True

def display_sidebar():
    """Display sidebar with navigation and user info"""
    with st.sidebar:
        st.markdown("## 🚀 Career Platform")
        
        # User info
        user_id = get_user_id()
        st.write(f"**User ID:** {user_id}")
        
        # Navigation
        st.markdown("### 📋 Navigation")
        
        # Main sections
        if st.button("🏠 Home", use_container_width=True):
            st.session_state.page = "home"
            st.rerun()
        
        if st.button("📝 Resume Builder", use_container_width=True):
            st.session_state.page = "resume_builder"
            st.rerun()
        
        if st.button("📝 Mock Test", use_container_width=True):
            st.session_state.page = "mock_test"
            st.rerun()
        
        if st.button("🎤 Mock Interview", use_container_width=True):
            st.session_state.page = "mock_interview"
            st.rerun()
        
        if st.button("📊 My Progress", use_container_width=True):
            st.session_state.page = "progress"
            st.rerun()
        
        # Divider
        st.markdown("---")
        
        # Quick actions
        st.markdown("### ⚡ Quick Actions")
        
        if st.button("🔄 Reset Session", use_container_width=True):
            # Clear session state
            for key in list(st.session_state.keys()):
                if key not in ['user_id']:
                    del st.session_state[key]
            st.rerun()
        
        # Divider
        st.markdown("---")
        
        # Help section
        st.markdown("### ❓ Help")
        st.markdown("""
        **Getting Started:**
        1. Create or upload your resume
        2. Take mock tests to assess skills
        3. Practice with mock interviews
        4. Track your progress
        
        **Features:**
        - ATS-friendly resume generation
        - AI-powered test questions
        - Voice-based interviews (coming soon)
        - Detailed feedback and scoring
        """)

def display_home_page():
    """Display home page with overview and features"""
    st.markdown('<h1 class="main-header">🚀 Career Preparation Platform</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    Welcome to your comprehensive career preparation platform! This tool helps you create ATS-friendly resumes, 
    take mock tests, and practice interviews - all powered by AI to give you the best preparation for your job search.
    """)
    
    # Features overview
    st.markdown("## 🎯 What You Can Do")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>📝 Resume Builder</h3>
            <p>Create, upload, or optimize your resume with AI assistance. Get ATS scores and improve your chances of passing automated screening systems.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <h3>📝 Mock Tests</h3>
            <p>Take customized tests based on your resume or job descriptions. Get detailed feedback and identify areas for improvement.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>🎤 Mock Interviews</h3>
            <p>Practice interviews with AI-generated questions. Get hints, tips, and detailed feedback on your performance.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <h3>📊 Progress Tracking</h3>
            <p>Track your improvement over time with detailed analytics and performance metrics.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Quick start section
    st.markdown("## 🚀 Quick Start")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📝 Create Resume", type="primary", use_container_width=True):
            st.session_state.page = "resume_builder"
            st.session_state.resume_action = "create"
            st.rerun()
    
    with col2:
        if st.button("📝 Take Mock Test", type="primary", use_container_width=True):
            st.session_state.page = "mock_test"
            st.rerun()
    
    with col3:
        if st.button("🎤 Start Interview", type="primary", use_container_width=True):
            st.session_state.page = "mock_interview"
            st.rerun()
    
    # Recent activity
    st.markdown("## 📈 Recent Activity")
    
    user_id = get_user_id()
    db = CareerPlatformDB()
    
    # Get recent resumes
    recent_resumes = db.get_user_resumes(user_id)[:3]
    if recent_resumes:
        st.write("**Recent Resumes:**")
        for resume in recent_resumes:
            st.write(f"- {resume['name']} (Score: {resume['ats_score']:.1f})")
    else:
        st.write("No recent resumes found. Create your first resume to get started!")
    
    # Get recent tests
    recent_tests = db.get_user_tests(user_id)[:3]
    if recent_tests:
        st.write("**Recent Tests:**")
        for test in recent_tests:
            st.write(f"- {test['test_type']} (Score: {test['score']:.1f}%)")
    
    # Get recent interviews
    recent_interviews = db.get_user_interviews(user_id)[:3]
    if recent_interviews:
        st.write("**Recent Interviews:**")
        for interview in recent_interviews:
            st.write(f"- Interview (Score: {interview['overall_score']:.1f}/10)")

def display_resume_builder_page():
    """Display resume builder page with options"""
    st.title("📝 Resume Builder")
    
    # Resume builder options
    st.markdown("### Choose Your Resume Building Option")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>🆕 Create New</h3>
            <p>Start from scratch with our AI-powered resume builder. Fill out a form and let AI create a professional, ATS-friendly resume.</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Create New Resume", type="primary", use_container_width=True):
            st.session_state.resume_action = "create"
            st.rerun()
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>📤 Upload & Enhance</h3>
            <p>Upload your existing resume and let AI analyze it. Add additional information to create a 100% better resume.</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Upload & Enhance", type="primary", use_container_width=True):
            st.session_state.resume_action = "upload"
            st.rerun()
    
    with col3:
        st.markdown("""
        <div class="feature-card">
            <h3>🎯 Optimize for JD</h3>
            <p>Upload your resume and a job description. Get a tailored resume optimized for that specific role.</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Optimize for Job", type="primary", use_container_width=True):
            st.session_state.resume_action = "optimize"
            st.rerun()
    
    # Handle resume actions
    if 'resume_action' in st.session_state:
        if st.session_state.resume_action == "create":
            creator = ResumeCreator()
            creator.run()
        
        elif st.session_state.resume_action == "upload":
            updater = ResumeUpdater()
            updater.run()
        
        elif st.session_state.resume_action == "optimize":
            optimizer = ResumeOptimizer()
            optimizer.run()

def display_mock_test_page():
    """Display mock test page"""
    st.title("📝 Mock Test")
    
    test_generator = MockTestGenerator()
    test_generator.run()

def display_mock_interview_page():
    """Display mock interview page"""
    st.title("🎤 Mock Interview")
    
    interview_conductor = MockInterviewConductor()
    interview_conductor.run()

def display_progress_page():
    """Display progress tracking page"""
    st.title("📊 My Progress")
    
    user_id = get_user_id()
    db = CareerPlatformDB()
    
    # Get user history
    history = db.get_user_history(user_id)
    
    # Overall statistics
    st.markdown("## 📈 Overall Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Resumes Created", len(history['resumes']))
    
    with col2:
        st.metric("Tests Taken", len(history['tests']))
    
    with col3:
        st.metric("Interviews Completed", len(history['interviews']))
    
    with col4:
        st.metric("Job Descriptions", len(history['job_descriptions']))
    
    # Resume progress
    if history['resumes']:
        st.markdown("## 📝 Resume Progress")
        
        for resume in history['resumes']:
            with st.expander(f"{resume['name']} - Score: {resume['ats_score']:.1f}"):
                st.write(f"**Created:** {resume['created_at']}")
                st.write(f"**ATS Score:** {resume['ats_score']:.1f}/100")
                st.write(f"**Template:** {resume['template']}")
                
                if resume['summary']:
                    st.write(f"**Summary:** {resume['summary'][:200]}...")
    
    # Test progress
    if history['tests']:
        st.markdown("## 📝 Test Progress")
        
        for test in history['tests']:
            with st.expander(f"{test['test_type']} - Score: {test['score']:.1f}%"):
                st.write(f"**Date:** {test['created_at']}")
                st.write(f"**Score:** {test['score']:.1f}%")
                st.write(f"**Questions:** {len(test['questions'])}")
                
                if test['feedback']:
                    st.write(f"**Feedback:** {test['feedback'][:200]}...")
    
    # Interview progress
    if history['interviews']:
        st.markdown("## 🎤 Interview Progress")
        
        for interview in history['interviews']:
            with st.expander(f"Interview - Score: {interview['overall_score']:.1f}/10"):
                st.write(f"**Date:** {interview['created_at']}")
                st.write(f"**Overall Score:** {interview['overall_score']:.1f}/10")
                st.write(f"**Questions:** {len(interview['questions'])}")
                
                if interview['feedback']:
                    st.write(f"**Feedback:** {interview['feedback'][:200]}...")
    
    # Performance trends
    if history['tests'] or history['interviews']:
        st.markdown("## 📊 Performance Trends")
        
        # Test scores over time
        if history['tests']:
            test_scores = [test['score'] for test in history['tests']]
            st.line_chart(test_scores)
            st.write("Test Scores Over Time")
        
        # Interview scores over time
        if history['interviews']:
            interview_scores = [interview['overall_score'] for interview in history['interviews']]
            st.line_chart(interview_scores)
            st.write("Interview Scores Over Time")

def main():
    """Main application function"""
    # Check API key
    if not check_api_key():
        return
    
    # Initialize database
    init_database()
    
    # Initialize session state
    if 'page' not in st.session_state:
        st.session_state.page = "home"
    
    # Display sidebar
    display_sidebar()
    
    # Main content area
    if st.session_state.page == "home":
        display_home_page()
    
    elif st.session_state.page == "resume_builder":
        display_resume_builder_page()
    
    elif st.session_state.page == "mock_test":
        display_mock_test_page()
    
    elif st.session_state.page == "mock_interview":
        display_mock_interview_page()
    
    elif st.session_state.page == "progress":
        display_progress_page()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>🚀 Career Preparation Platform | Powered by AI | Built with Streamlit</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
