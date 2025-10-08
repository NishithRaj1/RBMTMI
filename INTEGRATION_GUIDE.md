# 🚀 Streamlit Integration Guide

This guide provides comprehensive examples of how to integrate the enhanced backend modules with your Streamlit frontend.

## 📋 Function Signatures & Return Types

### 1. Resume Creation Module (`create_resume.py`)

#### Function: `create_resume_from_form(resume_data: Dict) -> Dict`

**Purpose**: Create a new resume from form data and return enhanced payload

**Parameters**:
- `resume_data`: Dictionary containing resume form data

**Returns**:
```python
{
    'resume_id': int,
    'parsed_resume_struct': Dict,
    'embeddings_id': str,
    'ats_score': float,
    'generated_resume': str,
    'scores': Dict
}
```

**Streamlit Integration Example**:
```python
import streamlit as st
from create_resume import create_resume_from_form

# In your Streamlit form
with st.form("resume_form"):
    name = st.text_input("Full Name")
    email = st.text_input("Email")
    # ... other form fields
    
    if st.form_submit_button("Generate Resume"):
        resume_data = {
            'name': name,
            'email': email,
            # ... other fields
        }
        
        result = create_resume_from_form(resume_data)
        
        if 'error' not in result:
            st.success("Resume created successfully!")
            st.session_state['current_resume_id'] = result['resume_id']
            st.session_state['current_resume_payload'] = result
            
            # Show next steps
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📝 Take Mock Test"):
                    st.session_state['test_resume_id'] = result['resume_id']
                    st.rerun()
            with col2:
                if st.button("🎤 Take Mock Interview"):
                    st.session_state['interview_resume_id'] = result['resume_id']
                    st.rerun()
        else:
            st.error(result['error'])
```

### 2. Resume Upload & Update Module (`upload_update_resume.py`)

#### Function: `upload_and_update_resume(uploaded_file, updated_data: Dict) -> Dict`

**Purpose**: Upload and update an existing resume with enhanced parsing

**Parameters**:
- `uploaded_file`: Streamlit uploaded file object
- `updated_data`: Dictionary containing updated resume data

**Returns**:
```python
{
    'resume_id': int,
    'parsed_resume_struct': Dict,
    'embeddings_id': str,
    'ats_score': float,
    'generated_resume': str,
    'scores': Dict
}
```

**Streamlit Integration Example**:
```python
import streamlit as st
from upload_update_resume import upload_and_update_resume

# File upload
uploaded_file = st.file_uploader("Upload Resume", type=['pdf', 'docx', 'txt'])

if uploaded_file:
    # Show parsed information
    st.info("Resume uploaded! Review and update the information below.")
    
    with st.form("update_form"):
        # Form fields pre-populated with parsed data
        name = st.text_input("Name")
        email = st.text_input("Email")
        # ... other fields
        
        if st.form_submit_button("Update Resume"):
            updated_data = {
                'name': name,
                'email': email,
                # ... other fields
            }
            
            result = upload_and_update_resume(uploaded_file, updated_data)
            
            if 'error' not in result:
                st.success("Resume updated successfully!")
                st.session_state['current_resume_id'] = result['resume_id']
                st.session_state['current_resume_payload'] = result
            else:
                st.error(result['error'])
```

### 3. Resume Optimization Module (`optimize_resume_jd.py`)

#### Function: `optimize_resume_for_jd(resume_text: str, jd_text: str, optimization_options: Dict) -> Dict`

**Purpose**: Optimize resume for a specific job description

**Parameters**:
- `resume_text`: Original resume text
- `jd_text`: Job description text
- `optimization_options`: Dictionary containing optimization preferences

**Returns**:
```python
{
    'resume_id': int,
    'jd_id': int,
    'parsed_resume_struct': Dict,
    'embeddings_id': str,
    'ats_score': float,
    'optimized_resume': str,
    'scores': Dict
}
```

**Streamlit Integration Example**:
```python
import streamlit as st
from optimize_resume_jd import optimize_resume_for_jd

# Job description input
jd_text = st.text_area("Job Description", height=200)

# Resume input (from file or existing)
resume_text = st.text_area("Resume Text", height=200)

# Optimization options
with st.expander("Optimization Options"):
    optimize_keywords = st.checkbox("Optimize Keywords", value=True)
    optimize_format = st.checkbox("Optimize Formatting", value=True)
    add_quantifiable = st.checkbox("Add Quantifiable Achievements", value=True)

if st.button("Optimize Resume"):
    optimization_options = {
        'optimize_keywords': optimize_keywords,
        'optimize_format': optimize_format,
        'add_quantifiable': add_quantifiable,
        'optimize_summary': True,
        'optimize_skills': True,
        'add_missing_skills': True,
        'custom_instructions': ''
    }
    
    result = optimize_resume_for_jd(resume_text, jd_text, optimization_options)
    
    if 'error' not in result:
        st.success("Resume optimized successfully!")
        st.session_state['current_resume_id'] = result['resume_id']
        st.session_state['current_jd_id'] = result['jd_id']
        st.session_state['current_resume_payload'] = result
        
        # Show optimized resume
        st.subheader("Optimized Resume")
        st.text_area("", result['optimized_resume'], height=400)
    else:
        st.error(result['error'])
```

### 4. Mock Test Module (`mock_test.py`)

#### Function: `generate_mock_test(resume_struct=None, jd_text=None, num_questions=10, difficulty='mixed') -> int`

**Purpose**: Generate a mock test based on resume or job description

**Parameters**:
- `resume_struct`: Parsed resume structure (optional)
- `jd_text`: Job description text (optional)
- `num_questions`: Number of questions to generate
- `difficulty`: Difficulty level ('easy', 'medium', 'hard', 'mixed')

**Returns**: `test_id` (int)

#### Function: `grade_mock_test(test_id, user_answers) -> Dict`

**Purpose**: Grade a mock test and provide detailed feedback

**Parameters**:
- `test_id`: ID of the test to grade
- `user_answers`: List of user answers

**Returns**:
```python
{
    'score': float,
    'per_question_feedback': List[Dict],
    'overall_feedback': str,
    'improvement_areas': List[str]
}
```

**Streamlit Integration Example**:
```python
import streamlit as st
from mock_test import generate_mock_test, grade_mock_test

# Test configuration
col1, col2 = st.columns(2)
with col1:
    num_questions = st.slider("Number of Questions", 5, 20, 10)
with col2:
    difficulty = st.selectbox("Difficulty", ['easy', 'medium', 'hard', 'mixed'])

if st.button("Generate Test"):
    # Get resume data from session state
    resume_payload = st.session_state.get('current_resume_payload', {})
    resume_struct = resume_payload.get('parsed_resume_struct')
    
    # Get JD data from session state
    jd_text = st.session_state.get('current_jd', '')
    
    test_id = generate_mock_test(
        resume_struct=resume_struct,
        jd_text=jd_text,
        num_questions=num_questions,
        difficulty=difficulty
    )
    
    if test_id:
        st.session_state['current_test_id'] = test_id
        st.success(f"Test generated with ID: {test_id}")
        st.rerun()
    else:
        st.error("Failed to generate test")

# Test taking interface
if 'current_test_id' in st.session_state:
    test_id = st.session_state['current_test_id']
    
    # Get test from database
    from database import CareerPlatformDB
    db = CareerPlatformDB()
    test_data = db.get_test(get_user_id(), test_id)
    
    if test_data and test_data['questions']:
        st.subheader("Take Your Test")
        
        user_answers = []
        for i, question in enumerate(test_data['questions']):
            st.write(f"**Question {i+1}:** {question['question']}")
            
            options = [opt.strip() for opt in question['options'] if opt.strip()]
            if len(options) >= 4:
                answer = st.radio(
                    f"Select your answer:",
                    options,
                    key=f"q{i}",
                    index=None
                )
                user_answers.append(answer)
        
        if st.button("Submit Test"):
            if len(user_answers) == len(test_data['questions']):
                result = grade_mock_test(test_id, user_answers)
                
                st.subheader("Test Results")
                st.metric("Score", f"{result['score']:.1f}%")
                
                st.subheader("Feedback")
                st.write(result['overall_feedback'])
                
                if result['improvement_areas']:
                    st.subheader("Areas for Improvement")
                    for area in result['improvement_areas']:
                        st.write(f"• {area}")
            else:
                st.error("Please answer all questions")
```

### 5. Mock Interview Module (`mock_interview.py`)

#### Function: `generate_mock_interview(resume_struct=None, jd_text=None, interview_type='mixed') -> int`

**Purpose**: Generate a mock interview based on resume or job description

**Parameters**:
- `resume_struct`: Parsed resume structure (optional)
- `jd_text`: Job description text (optional)
- `interview_type`: Type of interview ('technical', 'behavioral', 'general', 'mixed')

**Returns**: `interview_id` (int)

#### Function: `evaluate_interview(interview_id, user_answers) -> Dict`

**Purpose**: Evaluate interview answers and provide detailed feedback

**Parameters**:
- `interview_id`: ID of the interview to evaluate
- `user_answers`: List of user answers

**Returns**:
```python
{
    'score_overall': float,
    'question_results': List[Dict],
    'summary_actionable': str
}
```

**Streamlit Integration Example**:
```python
import streamlit as st
from mock_interview import generate_mock_interview, evaluate_interview

# Interview configuration
interview_type = st.selectbox(
    "Interview Type",
    ['technical', 'behavioral', 'general', 'mixed']
)

if st.button("Generate Interview"):
    # Get resume data from session state
    resume_payload = st.session_state.get('current_resume_payload', {})
    resume_struct = resume_payload.get('parsed_resume_struct')
    
    # Get JD data from session state
    jd_text = st.session_state.get('current_jd', '')
    
    interview_id = generate_mock_interview(
        resume_struct=resume_struct,
        jd_text=jd_text,
        interview_type=interview_type
    )
    
    if interview_id:
        st.session_state['current_interview_id'] = interview_id
        st.success(f"Interview generated with ID: {interview_id}")
        st.rerun()
    else:
        st.error("Failed to generate interview")

# Interview taking interface
if 'current_interview_id' in st.session_state:
    interview_id = st.session_state['current_interview_id']
    
    # Get interview from database
    from database import CareerPlatformDB
    db = CareerPlatformDB()
    interview_data = db.get_interview(get_user_id(), interview_id)
    
    if interview_data and interview_data['questions']:
        st.subheader("Mock Interview")
        
        user_answers = []
        for i, question in enumerate(interview_data['questions']):
            st.write(f"**Question {i+1}:** {question['question']}")
            
            # Show hint if available
            if question.get('hint'):
                with st.expander("💡 Hint"):
                    st.write(question['hint'])
            
            answer = st.text_area(
                f"Your Answer:",
                key=f"interview_q{i}",
                height=100
            )
            user_answers.append(answer)
        
        if st.button("Submit Interview"):
            if all(answer.strip() for answer in user_answers):
                result = evaluate_interview(interview_id, user_answers)
                
                st.subheader("Interview Results")
                st.metric("Overall Score", f"{result['score_overall']:.1f}/10")
                
                st.subheader("Detailed Feedback")
                st.write(result['summary_actionable'])
                
                # Show per-question feedback
                for i, q_result in enumerate(result['question_results']):
                    with st.expander(f"Question {i+1} - Score: {q_result['score']:.1f}/10"):
                        st.write(f"**Your Answer:** {user_answers[i]}")
                        st.write(f"**Feedback:** {q_result['comments']}")
            else:
                st.error("Please provide answers for all questions")
```

## 🔄 Complete Workflow Integration

### Example: Complete Resume-to-Test-to-Interview Flow

```python
import streamlit as st
from create_resume import create_resume_from_form
from mock_test import generate_mock_test, grade_mock_test
from mock_interview import generate_mock_interview, evaluate_interview

def main():
    st.title("🚀 Career Preparation Platform")
    
    # Initialize session state
    if 'workflow_step' not in st.session_state:
        st.session_state.workflow_step = 'resume_creation'
    
    # Step 1: Resume Creation
    if st.session_state.workflow_step == 'resume_creation':
        st.subheader("Step 1: Create Your Resume")
        
        with st.form("resume_form"):
            name = st.text_input("Full Name")
            email = st.text_input("Email")
            # ... other form fields
            
            if st.form_submit_button("Create Resume"):
                resume_data = {
                    'name': name,
                    'email': email,
                    # ... other fields
                }
                
                result = create_resume_from_form(resume_data)
                
                if 'error' not in result:
                    st.session_state['resume_payload'] = result
                    st.session_state['workflow_step'] = 'test_selection'
                    st.rerun()
                else:
                    st.error(result['error'])
    
    # Step 2: Test Selection
    elif st.session_state.workflow_step == 'test_selection':
        st.subheader("Step 2: Choose Your Next Step")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📝 Take Mock Test", use_container_width=True):
                st.session_state['workflow_step'] = 'mock_test'
                st.rerun()
        
        with col2:
            if st.button("🎤 Take Mock Interview", use_container_width=True):
                st.session_state['workflow_step'] = 'mock_interview'
                st.rerun()
    
    # Step 3: Mock Test
    elif st.session_state.workflow_step == 'mock_test':
        st.subheader("Step 3: Mock Test")
        
        if 'test_id' not in st.session_state:
            # Generate test
            resume_payload = st.session_state['resume_payload']
            test_id = generate_mock_test(
                resume_struct=resume_payload['parsed_resume_struct'],
                num_questions=10,
                difficulty='medium'
            )
            
            if test_id:
                st.session_state['test_id'] = test_id
                st.rerun()
            else:
                st.error("Failed to generate test")
        else:
            # Take test (implementation similar to above)
            # ... test taking logic ...
            
            if st.button("Complete Test"):
                # Grade test and show results
                # ... grading logic ...
                
                st.session_state['workflow_step'] = 'results'
                st.rerun()
    
    # Step 4: Mock Interview
    elif st.session_state.workflow_step == 'mock_interview':
        st.subheader("Step 3: Mock Interview")
        
        if 'interview_id' not in st.session_state:
            # Generate interview
            resume_payload = st.session_state['resume_payload']
            interview_id = generate_mock_interview(
                resume_struct=resume_payload['parsed_resume_struct'],
                interview_type='mixed'
            )
            
            if interview_id:
                st.session_state['interview_id'] = interview_id
                st.rerun()
            else:
                st.error("Failed to generate interview")
        else:
            # Take interview (implementation similar to above)
            # ... interview taking logic ...
    
    # Step 5: Results and Next Steps
    elif st.session_state.workflow_step == 'results':
        st.subheader("🎉 Congratulations! You've completed the workflow")
        
        # Show results summary
        # ... results display logic ...
        
        if st.button("Start Over"):
            # Reset session state
            for key in list(st.session_state.keys()):
                if key != 'workflow_step':
                    del st.session_state[key]
            st.session_state['workflow_step'] = 'resume_creation'
            st.rerun()

if __name__ == "__main__":
    main()
```

## 🛠️ Database Integration

### Helper Functions for Database Operations

```python
from database import CareerPlatformDB
from utils import get_user_id

# Initialize database
db = CareerPlatformDB()

# Get user's latest resume
user_id = get_user_id()
latest_resume = db.get_latest_resume(user_id)

# Get user's latest job description
latest_jd = db.get_latest_jd(user_id)

# Get user's test history
test_history = db.get_user_tests(user_id)

# Get user's interview history
interview_history = db.get_user_interviews(user_id)

# Get complete user history
complete_history = db.get_user_history(user_id)
```

## 🔧 Error Handling

### Best Practices for Error Handling

```python
def safe_function_call(func, *args, **kwargs):
    """Safely call a function with error handling"""
    try:
        result = func(*args, **kwargs)
        return result
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return None

# Example usage
result = safe_function_call(
    create_resume_from_form,
    resume_data
)

if result and 'error' not in result:
    # Process successful result
    st.success("Operation completed successfully!")
else:
    # Handle error
    st.error("Operation failed. Please try again.")
```

## 📊 Session State Management

### Recommended Session State Structure

```python
# Initialize session state
if 'user_data' not in st.session_state:
    st.session_state.user_data = {
        'current_resume_id': None,
        'current_jd_id': None,
        'current_test_id': None,
        'current_interview_id': None,
        'resume_payload': None,
        'workflow_step': 'resume_creation'
    }

# Access session state
current_resume_id = st.session_state.user_data['current_resume_id']
resume_payload = st.session_state.user_data['resume_payload']

# Update session state
st.session_state.user_data['current_resume_id'] = new_resume_id
st.session_state.user_data['resume_payload'] = new_payload
```

## 🚀 Quick Start Checklist

1. **Install Dependencies**: Ensure all required packages are installed
2. **Set Environment Variables**: Configure OpenAI API key in `.env` file
3. **Initialize Database**: The database will be created automatically on first run
4. **Import Modules**: Import the required modules in your Streamlit app
5. **Handle Session State**: Set up proper session state management
6. **Implement Error Handling**: Add try-catch blocks for robust error handling
7. **Test Integration**: Run the test suite to verify functionality

## 📝 Notes

- All functions return dictionaries with consistent structure
- Error responses include an 'error' key with error message
- Session state should be used to maintain workflow continuity
- Database operations are handled automatically by the modules
- OpenAI API key is required for AI-powered features
- All text processing is done locally for privacy

This integration guide provides everything needed to successfully integrate the enhanced backend modules with your Streamlit frontend application.
