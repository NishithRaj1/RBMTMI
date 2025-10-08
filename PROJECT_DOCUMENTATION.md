# 🚀 Career Preparation Platform - Complete Technical Documentation

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture & Technology Stack](#architecture--technology-stack)
3. [Core Modules Deep Dive](#core-modules-deep-dive)
4. [Data Flow & Workflows](#data-flow--workflows)
5. [LLM Integration & Prompts](#llm-integration--prompts)
6. [Scoring Algorithms](#scoring-algorithms)
7. [Database Schema](#database-schema)
8. [User Workflows](#user-workflows)
9. [API Integration Details](#api-integration-details)
10. [Deployment & Configuration](#deployment--configuration)

---

## 🎯 Project Overview

### What is this Platform?
The **Career Preparation Platform** is a comprehensive AI-powered system that helps job seekers create, optimize, and practice for their career advancement. It combines three main functionalities:

1. **Resume Builder & Optimizer** - Create and enhance resumes with AI
2. **Mock Test Generator** - Generate personalized technical tests
3. **Mock Interview Simulator** - Practice interviews with AI evaluation

### Key Features
- **AI-Powered Resume Generation** from form inputs
- **Resume Upload & Enhancement** with intelligent analysis
- **Job Description Optimization** for targeted applications
- **ATS Score Calculation** for compatibility assessment
- **Personalized Mock Tests** based on resume content
- **AI Interview Simulation** with comprehensive feedback
- **Progress Tracking** and performance analytics

---

## 🏗️ Architecture & Technology Stack

### Frontend
- **Streamlit** - Web application framework
- **Custom CSS** - Styling and UI enhancements
- **Interactive Forms** - User input collection

### Backend
- **Python 3.8+** - Core programming language
- **LangChain** - LLM framework and prompt management
- **OpenAI GPT API** - AI model integration
- **SQLite** - Local database storage

### AI/ML Components
- **OpenAI GPT-3.5-turbo** - Primary language model
- **Text Embeddings** - Semantic similarity calculations
- **Custom Prompt Engineering** - Specialized prompts for each task

### File Processing
- **PyPDF2/pdfplumber** - PDF text extraction
- **python-docx** - Word document processing
- **Text normalization** - Content cleaning and formatting

### Database
- **SQLite** - Relational database
- **JSON storage** - Complex data structures
- **Embeddings storage** - Vector representations

---

## 🔧 Core Modules Deep Dive

### 1. Resume Creation Module (`create_resume.py`)

#### Purpose
Creates new ATS-friendly resumes from user form inputs using AI generation.

#### Key Components
- **ResumeCreator Class** - Main handler for resume creation
- **Form Processing** - Collects user input data
- **AI Generation** - Uses LLM to create professional resumes
- **Score Calculation** - Evaluates resume quality
- **Database Storage** - Saves generated resumes

#### Workflow
1. **User Input Collection**
   ```python
   # Form fields collected:
   - Personal Information (name, email, phone, location)
   - Professional Summary
   - Education Details
   - Work Experience
   - Technical Skills
   - Projects
   - Certifications
   - Achievements
   ```

2. **Data Validation**
   ```python
   if not all([name, email, phone, location]):
       st.error("Please fill in all required fields")
       return
   ```

3. **AI Resume Generation**
   - Uses LangChain with OpenAI GPT-3.5-turbo
   - Temperature: 0.7 (balanced creativity/consistency)
   - Custom prompt template for professional resume creation

4. **Score Calculation**
   - ATS compatibility scoring
   - Content quality assessment
   - Formatting evaluation
   - Keyword density analysis

#### LLM Prompt Used
```python
prompt_template = """
Create a professional, ATS-friendly resume for the following candidate:

PERSONAL INFORMATION:
Name: {name}
Email: {email}
Phone: {phone}
Location: {location}
LinkedIn: {linkedin}

PROFESSIONAL SUMMARY:
{summary}

EDUCATION:
{education}

WORK EXPERIENCE:
{experience}

TECHNICAL SKILLS:
{skills}

PROJECTS:
{projects}

CERTIFICATIONS:
{certifications}

ACHIEVEMENTS:
{achievements}

TEMPLATE STYLE: {template}

INSTRUCTIONS:
1. Create a well-structured, professional resume
2. Use action verbs and quantifiable achievements
3. Optimize for ATS systems
4. Follow the {template} template style
5. Ensure proper formatting and sections
6. Make it compelling and professional

Generate the complete resume:
"""
```

### 2. Resume Upload & Update Module (`upload_update_resume.py`)

#### Purpose
Allows users to upload existing resumes and enhance them with AI assistance.

#### Key Components
- **ResumeUpdater Class** - Handles upload and enhancement
- **File Processing** - Extracts text from PDF/DOCX/TXT files
- **AI Analysis** - Analyzes resume completeness and quality
- **Enhancement Generation** - Improves existing resumes
- **Integration Planning** - Creates intelligent update strategies

#### Workflow
1. **File Upload & Processing**
   ```python
   # Supported formats: PDF, DOCX, DOC, TXT
   # Max file size: 10MB
   resume_text = extract_text_from_file(uploaded_file)
   ```

2. **AI Resume Analysis**
   ```python
   analysis = self.analyze_resume_completeness(resume_text)
   # Returns: present items, missing items, suggestions, quality assessment
   ```

3. **Enhancement Form**
   - User provides additional information
   - Selects enhancement features
   - Chooses style preferences

4. **Intelligent Integration**
   ```python
   integration_plan = self.create_integration_plan(
       original_resume, additional_info, analysis, style_preference
   )
   ```

5. **Enhanced Resume Generation**
   - Direct generation with simplified approach
   - Intelligent integration of new information
   - Style preference application

#### AI Analysis Prompt
```python
analysis_prompt = """
Analyze this resume and provide a structured assessment:

Resume Text: {resume_text}

Please analyze and return a JSON response with:
{
    "present": ["list of what's clearly present"],
    "missing": ["list of what's missing or could be improved"],
    "suggestions": ["specific actionable suggestions"],
    "overall_quality": "assessment (poor/fair/good/excellent)",
    "ats_readiness": "assessment (poor/fair/good/excellent)",
    "current_status": {
        "graduation_status": "current status mentioned",
        "experience_level": "experience level indicated",
        "skill_level": "skill proficiency levels",
        "achievement_style": "how achievements are presented"
    }
}

Focus on:
- Contact information completeness
- Professional summary quality
- Work experience detail and quantification
- Skills relevance and specificity
- Education information
- Projects, certifications, achievements
- Overall structure and formatting
- ATS optimization factors
"""
```

### 3. Resume Optimization Module (`optimize_resume_jd.py`)

#### Purpose
Optimizes existing resumes to match specific job descriptions for targeted applications.

#### Key Components
- **ResumeOptimizer Class** - Handles JD-based optimization
- **Job Description Processing** - Extracts requirements and keywords
- **Similarity Analysis** - Calculates resume-JD compatibility
- **Optimization Generation** - Creates targeted resume versions

#### Workflow
1. **Job Description Input**
   - File upload (PDF/DOCX/TXT) or manual input
   - Automatic extraction of job details

2. **Resume Upload**
   - Existing resume file processing
   - Text extraction and parsing

3. **Compatibility Analysis**
   ```python
   # Calculate similarity between resume and JD
   resume_embedding = get_embeddings(resume_text)
   jd_embedding = get_embeddings(jd_text)
   similarity = calculate_similarity(resume_embedding, jd_embedding)
   ```

4. **Optimization Generation**
   - AI-powered resume customization
   - Keyword integration
   - Experience alignment
   - Skills highlighting

#### Optimization Prompt
```python
optimization_prompt = """
Optimize this resume for the specific job description:

ORIGINAL RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}

JOB REQUIREMENTS:
{job_requirements}

CURRENT ATS SCORE: {current_score}

OPTIMIZATION GOALS:
1. Increase keyword match with job requirements
2. Highlight relevant experience and skills
3. Align achievements with job responsibilities
4. Improve ATS compatibility score
5. Maintain professional quality and authenticity

Generate the optimized resume:
"""
```

### 4. Mock Test Module (`mock_test.py`)

#### Purpose
Generates personalized technical tests based on resume content and job descriptions.

#### Key Components
- **MockTestGenerator Class** - Handles test generation and evaluation
- **Content Analysis** - Analyzes resume for technical areas
- **Question Generation** - Creates relevant test questions
- **Answer Evaluation** - Provides detailed feedback

#### Workflow
1. **Content Analysis**
   ```python
   analysis = self.analyze_resume_content(resume_struct)
   # Extracts: technical_skills, experience_level, key_projects, industries
   ```

2. **Test Configuration**
   - Test type (Technical, Behavioral, Industry-specific, Mixed)
   - Difficulty level (Beginner, Intermediate, Advanced, Mixed)
   - Number of questions (default: 10)
   - Time limit (default: 30 minutes)

3. **Question Generation**
   ```python
   questions = self.generate_questions(analysis, test_type, difficulty, num_questions)
   ```

4. **Test Execution**
   - User answers questions
   - Real-time progress tracking
   - Time management

5. **Evaluation & Feedback**
   ```python
   evaluation = self.evaluate_answers(questions, user_answers)
   # Provides: scores, feedback, improvement areas
   ```

#### Question Generation Prompt
```python
question_prompt = """
Generate {num_questions} high-quality {test_type} questions for a {difficulty} level candidate.

CANDIDATE PROFILE:
Technical Skills: {technical_skills}
Experience Level: {experience_level}
Key Projects: {key_projects}
Industries: {industries}

QUESTION REQUIREMENTS:
1. Questions should be relevant to the candidate's background
2. Difficulty should match {difficulty} level
3. Include a mix of theoretical and practical questions
4. Provide clear, unambiguous questions
5. Include expected answers and evaluation criteria

Return JSON format:
{
    "questions": [
        {
            "question": "Question text",
            "type": "multiple_choice|open_ended|coding",
            "difficulty": "beginner|intermediate|advanced",
            "category": "technical_category",
            "expected_answer": "Expected answer or key points",
            "evaluation_criteria": "How to evaluate the answer"
        }
    ]
}
"""
```

### 5. Mock Interview Module (`mock_interview.py`)

#### Purpose
Conducts AI-powered mock interviews with comprehensive evaluation and feedback.

#### Key Components
- **MockInterviewConductor Class** - Handles interview simulation
- **Context Analysis** - Analyzes candidate and job requirements
- **Question Generation** - Creates personalized interview questions
- **Response Evaluation** - Provides detailed assessment

#### Workflow
1. **Context Analysis**
   ```python
   context = self.analyze_interview_context(resume_struct, jd_text, interview_type)
   # Determines: candidate_profile, job_requirements, interview_focus, difficulty_level
   ```

2. **Interview Configuration**
   - Interview type (Technical, Behavioral, General, Mixed)
   - Focus areas based on job requirements
   - Difficulty level adjustment

3. **Question Generation**
   ```python
   questions = self.generate_interview_questions(context, interview_type, num_questions)
   ```

4. **Interview Simulation**
   - One question at a time presentation
   - Hints and tips available
   - Time tracking per question

5. **Comprehensive Evaluation**
   ```python
   evaluation = self.evaluate_interview_performance(questions, answers, context)
   # Provides: overall_score, question_scores, feedback, improvement_areas
   ```

#### Interview Question Prompt
```python
interview_prompt = """
Generate {num_questions} interview questions for a {interview_type} interview.

CANDIDATE PROFILE:
Experience Level: {experience_level}
Technical Skills: {technical_skills}
Key Projects: {key_projects}
Work Experience: {work_experience}

JOB REQUIREMENTS:
Required Skills: {required_skills}
Responsibilities: {responsibilities}
Experience Level: {required_experience}
Industry: {industry}

INTERVIEW FOCUS: {interview_focus}
DIFFICULTY LEVEL: {difficulty_level}

QUESTION REQUIREMENTS:
1. Questions should be personalized based on candidate background
2. Include follow-up questions for deeper assessment
3. Provide hints and tips for each question
4. Include evaluation criteria
5. Mix of technical and behavioral questions

Return JSON format:
{
    "questions": [
        {
            "question": "Main question",
            "follow_up": "Follow-up question",
            "hints": ["Hint 1", "Hint 2"],
            "tips": ["Tip 1", "Tip 2"],
            "evaluation_criteria": "How to evaluate the answer",
            "category": "question_category"
        }
    ]
}
"""
```

---

## 🔄 Data Flow & Workflows

### 1. Resume Creation Workflow

```mermaid
graph TD
    A[User Input Form] --> B[Data Validation]
    B --> C[LLM Prompt Generation]
    C --> D[OpenAI GPT-3.5-turbo]
    D --> E[Resume Generation]
    E --> F[Score Calculation]
    F --> G[Database Storage]
    G --> H[Display Results]
    H --> I[Download Option]
```

**Detailed Steps:**
1. **User fills form** with personal/professional information
2. **Validation** ensures required fields are complete
3. **Prompt construction** combines user data with template
4. **LLM processing** generates professional resume
5. **Scoring algorithm** evaluates quality and ATS compatibility
6. **Database storage** saves resume with metadata
7. **Results display** shows generated resume and scores
8. **Download option** allows user to save resume

### 2. Resume Upload & Enhancement Workflow

```mermaid
graph TD
    A[File Upload] --> B[Text Extraction]
    B --> C[AI Analysis]
    C --> D[Enhancement Form]
    D --> E[Integration Planning]
    E --> F[Enhanced Generation]
    F --> G[Score Calculation]
    G --> H[Database Storage]
    H --> I[Results Display]
```

**Detailed Steps:**
1. **File upload** (PDF/DOCX/TXT) with size validation
2. **Text extraction** using specialized libraries
3. **AI analysis** identifies strengths, weaknesses, and suggestions
4. **Enhancement form** collects additional information
5. **Integration planning** creates intelligent update strategy
6. **Enhanced generation** produces improved resume
7. **Score calculation** compares before/after quality
8. **Database storage** saves enhanced version
9. **Results display** shows improvements and scores

### 3. Mock Test Workflow

```mermaid
graph TD
    A[Resume/JD Input] --> B[Content Analysis]
    B --> C[Test Configuration]
    C --> D[Question Generation]
    D --> E[Test Execution]
    E --> F[Answer Collection]
    F --> G[AI Evaluation]
    G --> H[Score Calculation]
    H --> I[Feedback Generation]
    I --> J[Results Display]
```

**Detailed Steps:**
1. **Input processing** analyzes resume or job description
2. **Content analysis** extracts technical areas and experience level
3. **Test configuration** sets type, difficulty, and question count
4. **Question generation** creates personalized questions
5. **Test execution** presents questions with time tracking
6. **Answer collection** stores user responses
7. **AI evaluation** assesses answer quality and correctness
8. **Score calculation** provides numerical assessment
9. **Feedback generation** creates improvement suggestions
10. **Results display** shows comprehensive evaluation

### 4. Mock Interview Workflow

```mermaid
graph TD
    A[Resume/JD Input] --> B[Context Analysis]
    B --> C[Interview Configuration]
    C --> D[Question Generation]
    D --> E[Interview Simulation]
    E --> F[Response Collection]
    F --> G[AI Evaluation]
    G --> H[Score Calculation]
    H --> I[Feedback Generation]
    I --> J[Results Display]
```

**Detailed Steps:**
1. **Input processing** analyzes candidate profile and job requirements
2. **Context analysis** determines interview focus and difficulty
3. **Interview configuration** sets type and parameters
4. **Question generation** creates personalized interview questions
5. **Interview simulation** conducts one-on-one interview experience
6. **Response collection** captures candidate answers
7. **AI evaluation** assesses communication, content, and relevance
8. **Score calculation** provides multi-dimensional scoring
9. **Feedback generation** creates actionable improvement areas
10. **Results display** shows comprehensive interview assessment

---

## 🤖 LLM Integration & Prompts

### OpenAI Configuration
```python
# Model Settings
OPENAI_MODEL = "gpt-3.5-turbo"  # Primary model
TEMPERATURE = 0.7  # Balanced creativity/consistency
MAX_TOKENS = 2000  # Response length limit

# API Integration
llm = ChatOpenAI(
    openai_api_key=OPENAI_API_KEY,
    model_name=OPENAI_MODEL,
    temperature=0.7
)
```

### Prompt Engineering Strategy

#### 1. Resume Generation Prompts
**Purpose:** Create professional, ATS-friendly resumes
**Key Elements:**
- Structured data input
- Template specification
- ATS optimization instructions
- Professional formatting requirements

**Example Prompt Structure:**
```python
resume_prompt = """
Create a professional, ATS-friendly resume for:

PERSONAL INFORMATION:
Name: {name}
Email: {email}
Phone: {phone}
Location: {location}

PROFESSIONAL SUMMARY:
{summary}

[Additional sections...]

INSTRUCTIONS:
1. Use action verbs and quantifiable achievements
2. Optimize for ATS systems
3. Follow {template} template style
4. Ensure proper formatting
5. Make it compelling and professional

Generate the complete resume:
"""
```

#### 2. Resume Analysis Prompts
**Purpose:** Analyze existing resumes for completeness and quality
**Key Elements:**
- Structured JSON response format
- Comprehensive assessment criteria
- Actionable improvement suggestions
- Quality scoring guidelines

**Example Prompt Structure:**
```python
analysis_prompt = """
Analyze this resume and provide structured assessment:

Resume Text: {resume_text}

Return JSON with:
{
    "present": ["what's present"],
    "missing": ["what's missing"],
    "suggestions": ["actionable suggestions"],
    "overall_quality": "assessment",
    "ats_readiness": "assessment"
}

Focus on: contact info, summary quality, experience detail, 
skills relevance, education, projects, certifications, 
structure, formatting, ATS optimization.
"""
```

#### 3. Test Generation Prompts
**Purpose:** Create personalized technical test questions
**Key Elements:**
- Candidate profile analysis
- Difficulty level matching
- Question type variety
- Evaluation criteria

**Example Prompt Structure:**
```python
test_prompt = """
Generate {num_questions} {test_type} questions for {difficulty} level.

CANDIDATE PROFILE:
Technical Skills: {technical_skills}
Experience Level: {experience_level}
Key Projects: {key_projects}

Return JSON format with questions, types, difficulty, 
expected answers, and evaluation criteria.
"""
```

#### 4. Interview Generation Prompts
**Purpose:** Create personalized interview questions
**Key Elements:**
- Context-aware question generation
- Follow-up question inclusion
- Hints and tips provision
- Comprehensive evaluation criteria

**Example Prompt Structure:**
```python
interview_prompt = """
Generate {num_questions} {interview_type} interview questions.

CANDIDATE PROFILE: {candidate_profile}
JOB REQUIREMENTS: {job_requirements}
INTERVIEW FOCUS: {interview_focus}

Return JSON with questions, follow-ups, hints, tips, 
and evaluation criteria.
"""
```

### Embeddings Integration
```python
# Text Embeddings for Similarity
def get_embeddings(text: str, model: str = "text-embedding-3-small") -> List[float]:
    client = OpenAI(api_key=OPENAI_API_KEY)
    response = client.embeddings.create(
        input=text,
        model=model
    )
    return response.data[0].embedding

# Similarity Calculation
def calculate_similarity(embedding1: List[float], embedding2: List[float]) -> float:
    # Cosine similarity calculation
    dot_product = np.dot(embedding1, embedding2)
    norm_a = np.linalg.norm(embedding1)
    norm_b = np.linalg.norm(embedding2)
    return dot_product / (norm_a * norm_b)
```

---

## 📊 Scoring Algorithms

### 1. ATS Score Calculation

#### Purpose
Evaluates resume compatibility with Applicant Tracking Systems (ATS).

#### Algorithm Components
```python
def calculate_ats_score(resume_struct: Dict, jd_text: Optional[str] = None) -> Dict:
    # 1. Keyword Coverage (30% weight)
    keyword_score = calculate_keyword_coverage(resume_text, jd_text)
    
    # 2. Embedding Similarity (50% weight) - if JD provided
    embedding_score = calculate_embedding_similarity(resume_text, jd_text)
    
    # 3. Structure/Form (20% weight)
    structure_score = calculate_structure_score(resume_struct)
    
    # Total weighted score
    total_score = (
        keyword_score * 0.3 +
        embedding_score * 0.5 +
        structure_score * 0.2
    )
    
    return {
        "score": min(total_score, 100),
        "breakdown": {
            "keyword_coverage": keyword_score,
            "embedding_similarity": embedding_score,
            "structure_form": structure_score
        }
    }
```

#### Keyword Coverage (30% weight)
```python
def calculate_keyword_coverage(resume_text: str, jd_text: str) -> float:
    if jd_text:
        # Extract keywords from job description
        jd_keywords = extract_jd_keywords(jd_text)
        matched_keywords = [kw for kw in jd_keywords if kw.lower() in resume_text.lower()]
        return (len(matched_keywords) / len(jd_keywords)) * 30
    else:
        # Use default ATS keywords
        ats_keywords = ["skills", "experience", "education", "certifications", "achievements"]
        matched_count = sum(1 for kw in ats_keywords if kw.lower() in resume_text.lower())
        return (matched_count / len(ats_keywords)) * 30
```

#### Embedding Similarity (50% weight)
```python
def calculate_embedding_similarity(resume_text: str, jd_text: str) -> float:
    if jd_text:
        resume_embedding = get_embeddings(resume_text)
        jd_embedding = get_embeddings(jd_text)
        similarity = calculate_similarity(resume_embedding, jd_embedding)
        return similarity * 50
    else:
        return 25  # Default middle score
```

#### Structure Score (20% weight)
```python
def calculate_structure_score(resume_struct: Dict) -> float:
    score = 0.0
    
    # Required fields check
    if resume_struct.get('name'): score += 2
    if resume_struct.get('contact', {}).get('email'): score += 2
    if resume_struct.get('contact', {}).get('phone'): score += 2
    if resume_struct.get('experiences'): score += 4
    if resume_struct.get('education'): score += 4
    if resume_struct.get('skills'): score += 3
    if resume_struct.get('summary'): score += 3
    
    return min(score, 20)
```

### 2. Content Quality Assessment

#### Purpose
Evaluates the quality and impact of resume content.

#### Algorithm Components
```python
def assess_content_quality(resume_text: str) -> float:
    score = 0
    
    # Quantifiable achievements (25 points)
    if any(word in resume_text.lower() for word in ['%', 'increased', 'decreased', 'improved', 'reduced']):
        score += 25
    
    # Action verbs (25 points)
    action_verbs = ['developed', 'created', 'implemented', 'managed', 'led', 'designed', 'built', 'optimized']
    if any(verb in resume_text.lower() for verb in action_verbs):
        score += 25
    
    # Content length (25 points)
    if len(resume_text.split()) > 200:
        score += 25
    
    # Professional language (25 points)
    professional_words = ['experience', 'skills', 'achievements', 'responsibilities']
    if any(word in resume_text.lower() for word in professional_words):
        score += 25
    
    return min(score, 100)
```

### 3. Formatting Assessment

#### Purpose
Evaluates resume formatting and structure quality.

#### Algorithm Components
```python
def assess_formatting(resume_text: str) -> float:
    score = 0
    
    # Section headers (50 points)
    sections = ['education', 'experience', 'skills', 'projects', 'certifications']
    found_sections = sum(1 for section in sections if section in resume_text.lower())
    score += (found_sections / len(sections)) * 50
    
    # Bullet points (25 points)
    if '•' in resume_text or '-' in resume_text:
        score += 25
    
    # Line breaks (25 points)
    if resume_text.count('\n') > 10:
        score += 25
    
    return min(score, 100)
```

### 4. Test Scoring Algorithm

#### Purpose
Evaluates mock test performance with detailed breakdown.

#### Algorithm Components
```python
def calculate_test_score(questions: List, user_answers: List) -> Dict:
    scores = []
    
    for i, (question, answer) in enumerate(zip(questions, user_answers)):
        # AI evaluation of each answer
        evaluation = evaluate_answer(question, answer)
        scores.append(evaluation)
    
    # Calculate weighted overall score
    overall_score = (
        sum(s['correctness'] for s in scores) * TEST_SCORE_WEIGHTS['correctness'] +
        sum(s['completeness'] for s in scores) * TEST_SCORE_WEIGHTS['completeness'] +
        sum(s['clarity'] for s in scores) * TEST_SCORE_WEIGHTS['clarity']
    ) / len(scores)
    
    return {
        "overall_score": overall_score,
        "question_scores": scores,
        "breakdown": {
            "correctness": sum(s['correctness'] for s in scores) / len(scores),
            "completeness": sum(s['completeness'] for s in scores) / len(scores),
            "clarity": sum(s['clarity'] for s in scores) / len(scores)
        }
    }
```

### 5. Interview Scoring Algorithm

#### Purpose
Evaluates mock interview performance across multiple dimensions.

#### Algorithm Components
```python
def calculate_interview_score(questions: List, answers: List, context: Dict) -> Dict:
    scores = []
    
    for question, answer in zip(questions, answers):
        # Multi-dimensional evaluation
        evaluation = {
            "content_quality": evaluate_content_quality(question, answer),
            "communication": evaluate_communication_skills(answer),
            "confidence": evaluate_confidence_level(answer),
            "relevance": evaluate_relevance_to_question(question, answer)
        }
        scores.append(evaluation)
    
    # Calculate weighted overall score
    overall_score = (
        sum(s['content_quality'] for s in scores) * INTERVIEW_SCORE_WEIGHTS['content_quality'] +
        sum(s['communication'] for s in scores) * INTERVIEW_SCORE_WEIGHTS['communication'] +
        sum(s['confidence'] for s in scores) * INTERVIEW_SCORE_WEIGHTS['confidence'] +
        sum(s['relevance'] for s in scores) * INTERVIEW_SCORE_WEIGHTS['relevance']
    ) / len(scores)
    
    return {
        "overall_score": overall_score,
        "question_scores": scores,
        "breakdown": {
            "content_quality": sum(s['content_quality'] for s in scores) / len(scores),
            "communication": sum(s['communication'] for s in scores) / len(scores),
            "confidence": sum(s['confidence'] for s in scores) / len(scores),
            "relevance": sum(s['relevance'] for s in scores) / len(scores)
        }
    }
```

---

## 🗄️ Database Schema

### Tables Overview

#### 1. Resumes Table
```sql
CREATE TABLE resumes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    name TEXT,
    email TEXT,
    phone TEXT,
    location TEXT,
    linkedin TEXT,
    summary TEXT,
    education TEXT,
    experience TEXT,
    skills TEXT,
    projects TEXT,
    certifications TEXT,
    achievements TEXT,
    template TEXT,
    ats_score REAL,
    parsed_struct TEXT,  -- JSON structure
    embeddings_id TEXT,
    file_path TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 2. Tests Table
```sql
CREATE TABLE tests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    resume_id INTEGER,
    jd_id INTEGER,
    test_type TEXT,
    difficulty TEXT,
    questions TEXT,  -- JSON array
    user_answers TEXT,  -- JSON array
    correct_answers TEXT,  -- JSON array
    score REAL,
    feedback TEXT,
    per_question_feedback TEXT,  -- JSON array
    improvement_areas TEXT,  -- JSON array
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (resume_id) REFERENCES resumes (id),
    FOREIGN KEY (jd_id) REFERENCES job_descriptions (id)
);
```

#### 3. Interviews Table
```sql
CREATE TABLE interviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    resume_id INTEGER,
    jd_id INTEGER,
    interview_type TEXT,
    questions TEXT,  -- JSON array
    user_answers TEXT,  -- JSON array
    scores TEXT,  -- JSON array
    overall_score REAL,
    feedback TEXT,
    question_results TEXT,  -- JSON array
    summary_actionable TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (resume_id) REFERENCES resumes (id),
    FOREIGN KEY (jd_id) REFERENCES job_descriptions (id)
);
```

#### 4. Job Descriptions Table
```sql
CREATE TABLE job_descriptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    title TEXT,
    company TEXT,
    description TEXT,
    requirements TEXT,
    parsed_keywords TEXT,  -- JSON array
    embeddings_id TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Data Relationships
- **Users** can have multiple **Resumes**
- **Resumes** can be used for multiple **Tests** and **Interviews**
- **Job Descriptions** can be used for **Tests** and **Interviews**
- **Tests** and **Interviews** are linked to specific **Resumes** and **Job Descriptions**

### JSON Storage Examples

#### Parsed Resume Structure
```json
{
    "name": "John Doe",
    "contact": {
        "email": "john.doe@email.com",
        "phone": "+1 (555) 123-4567",
        "location": "New York, NY",
        "linkedin": "https://linkedin.com/in/johndoe"
    },
    "summary": "Experienced software engineer...",
    "experiences": [
        {
            "title": "Senior Software Engineer",
            "company": "Tech Corp",
            "start": "2020",
            "end": "2023",
            "bullets": ["Developed web applications...", "Led team of 5..."]
        }
    ],
    "education": [
        {
            "degree": "Bachelor of Science in Computer Science",
            "institution": "University Name",
            "year": "2020",
            "score": "3.8/4.0"
        }
    ],
    "skills": ["Python", "JavaScript", "React", "Node.js"],
    "projects": [
        {
            "name": "E-commerce Platform",
            "description": "Full-stack application...",
            "technologies": ["React", "Node.js", "MongoDB"]
        }
    ],
    "certifications": ["AWS Certified Solutions Architect"],
    "parsing_issues": []
}
```

#### Test Questions Structure
```json
[
    {
        "question": "Explain the difference between REST and GraphQL APIs",
        "type": "open_ended",
        "difficulty": "intermediate",
        "category": "web_development",
        "expected_answer": "REST is a stateless architecture...",
        "evaluation_criteria": "Should mention statelessness, HTTP methods, caching..."
    }
]
```

#### Interview Questions Structure
```json
[
    {
        "question": "Tell me about a challenging project you worked on",
        "follow_up": "How did you overcome the main obstacles?",
        "hints": ["Focus on specific challenges", "Mention your problem-solving approach"],
        "tips": ["Use STAR method", "Quantify your impact"],
        "evaluation_criteria": "Should demonstrate problem-solving, communication, and impact",
        "category": "behavioral"
    }
]
```

---

## 👥 User Workflows

### 1. Complete Resume Creation Workflow

#### Step-by-Step Process
1. **User Access**
   - Navigate to "Create New Resume"
   - System displays comprehensive form

2. **Information Collection**
   ```
   Personal Information:
   - Full Name (required)
   - Email (required)
   - Phone (required)
   - Location (required)
   - LinkedIn Profile (optional)
   
   Professional Information:
   - Professional Summary
   - Education Details
   - Work Experience
   - Technical Skills
   - Projects
   - Certifications
   - Achievements
   
   Template Selection:
   - Professional, Modern, Creative, Academic
   ```

3. **Data Processing**
   - Form validation ensures required fields
   - Data sanitization and formatting
   - Template selection processing

4. **AI Generation**
   - Prompt construction with user data
   - LLM processing (GPT-3.5-turbo)
   - Resume generation with professional formatting

5. **Quality Assessment**
   - ATS score calculation
   - Content quality evaluation
   - Formatting assessment
   - Keyword density analysis

6. **Results Display**
   - Generated resume preview
   - Score breakdown with visual indicators
   - Improvement suggestions
   - Download option

7. **Database Storage**
   - Resume data saved with metadata
   - User session tracking
   - Progress history maintenance

#### User Experience Flow
```
Form Input → Validation → AI Processing → Score Calculation → Results Display → Download
     ↓              ↓              ↓              ↓              ↓              ↓
  User Data → Error Handling → LLM Generation → Quality Metrics → Visual Feedback → File Export
```

### 2. Resume Upload & Enhancement Workflow

#### Step-by-Step Process
1. **File Upload**
   - User uploads existing resume (PDF/DOCX/TXT)
   - File size validation (max 10MB)
   - Format verification

2. **Text Extraction**
   ```
   PDF Processing:
   - pdfplumber (primary)
   - PyPDF2 (fallback)
   - Intelligent line joining
   - De-hyphenation
   
   DOCX Processing:
   - python-docx library
   - Paragraph extraction
   - Table content extraction
   - Header/footer processing
   
   TXT Processing:
   - Multiple encoding detection
   - Error handling for corrupted files
   ```

3. **AI Analysis**
   - Resume completeness assessment
   - Quality evaluation
   - Missing elements identification
   - Improvement suggestions generation

4. **Enhancement Form**
   ```
   Additional Information:
   - Contact information updates
   - Additional skills/experience
   - Achievement updates
   - Status changes (e.g., graduation)
   
   Enhancement Features:
   - ATS Optimization
   - Action Verbs
   - Quantifiable Achievements
   - Industry Keywords
   - Professional Formatting
   
   Style Preferences:
   - Full Professional
   - Technical Focus
   - Achievement-Oriented
   - Creative
   - Academic
   - Startup/Innovation
   ```

5. **Intelligent Integration**
   - Integration plan creation
   - Smart content merging
   - Style preference application
   - Update strategy development

6. **Enhanced Generation**
   - Direct resume enhancement
   - Intelligent content integration
   - Professional formatting application
   - Quality improvement implementation

7. **Results & Comparison**
   - Before/after comparison
   - Score improvement display
   - Enhancement summary
   - Download options

#### User Experience Flow
```
File Upload → Text Extraction → AI Analysis → Enhancement Form → Integration Planning → Enhanced Generation → Results
     ↓              ↓              ↓              ↓              ↓              ↓              ↓
  Validation → Content Processing → Quality Assessment → User Input → Smart Merging → Professional Output → Comparison
```

### 3. Mock Test Workflow

#### Step-by-Step Process
1. **Test Source Selection**
   ```
   Options:
   - Use existing resume
   - Upload resume file
   - Upload job description
   - Manual text input
   - Combined resume + JD
   ```

2. **Content Analysis**
   - Technical skills extraction
   - Experience level determination
   - Key projects identification
   - Industry analysis

3. **Test Configuration**
   ```
   Test Parameters:
   - Test Type: Technical, Behavioral, Industry-specific, Mixed
   - Difficulty: Beginner, Intermediate, Advanced, Mixed
   - Question Count: 5-20 questions
   - Time Limit: 15-60 minutes
   ```

4. **Question Generation**
   - Personalized question creation
   - Difficulty level matching
   - Category distribution
   - Answer key generation

5. **Test Execution**
   ```
   User Experience:
   - Question presentation
   - Answer input (text/multiple choice)
   - Progress tracking
   - Time management
   - Navigation controls
   ```

6. **Answer Evaluation**
   - AI-powered answer assessment
   - Correctness evaluation
   - Completeness analysis
   - Clarity assessment

7. **Results & Feedback**
   - Overall score calculation
   - Per-question feedback
   - Improvement areas identification
   - Study recommendations

#### User Experience Flow
```
Source Selection → Content Analysis → Test Configuration → Question Generation → Test Execution → Evaluation → Feedback
     ↓              ↓              ↓              ↓              ↓              ↓              ↓
  Input Processing → Skill Extraction → Parameter Setting → AI Generation → User Interaction → AI Assessment → Results
```

### 4. Mock Interview Workflow

#### Step-by-Step Process
1. **Interview Context Setup**
   ```
   Input Sources:
   - Resume analysis
   - Job description analysis
   - Interview type selection
   - Focus area determination
   ```

2. **Context Analysis**
   - Candidate profile assessment
   - Job requirements analysis
   - Interview focus determination
   - Difficulty level adjustment

3. **Interview Configuration**
   ```
   Interview Parameters:
   - Type: Technical, Behavioral, General, Mixed
   - Focus Areas: Based on job requirements
   - Question Count: 5-15 questions
   - Time per Question: 2-5 minutes
   ```

4. **Question Generation**
   - Personalized interview questions
   - Follow-up question creation
   - Hints and tips generation
   - Evaluation criteria definition

5. **Interview Simulation**
   ```
   User Experience:
   - One question at a time
   - Hints and tips available
   - Time tracking
   - Answer submission
   - Progress indication
   ```

6. **Response Evaluation**
   - Multi-dimensional assessment
   - Content quality evaluation
   - Communication skills analysis
   - Confidence level assessment
   - Relevance scoring

7. **Comprehensive Feedback**
   - Overall performance score
   - Per-question detailed feedback
   - Improvement recommendations
   - Actionable next steps

#### User Experience Flow
```
Context Setup → Analysis → Configuration → Question Generation → Interview Simulation → Evaluation → Feedback
     ↓              ↓              ↓              ↓              ↓              ↓              ↓
  Input Processing → Profile Assessment → Parameter Setting → AI Generation → User Interaction → AI Assessment → Results
```

---

## 🔌 API Integration Details

### OpenAI API Integration

#### Configuration
```python
# Environment Variables
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

# LangChain Integration
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate

llm = ChatOpenAI(
    openai_api_key=OPENAI_API_KEY,
    model_name=OPENAI_MODEL,
    temperature=0.7
)
```

#### API Usage Patterns

##### 1. Resume Generation
```python
# Prompt Template
resume_prompt = PromptTemplate(
    input_variables=["name", "email", "phone", "location", "summary", "education", "experience", "skills", "projects", "certifications", "achievements", "template"],
    template=resume_generation_template
)

# LLM Chain
resume_chain = LLMChain(llm=llm, prompt=resume_prompt)

# Generation
response = resume_chain.run(
    name=name,
    email=email,
    phone=phone,
    location=location,
    summary=summary,
    education=education,
    experience=experience,
    skills=skills,
    projects=projects,
    certifications=certifications,
    achievements=achievements,
    template=template
)
```

##### 2. Resume Analysis
```python
# Analysis Prompt
analysis_prompt = PromptTemplate(
    input_variables=["resume_text"],
    template=analysis_template
)

# Analysis Chain
analysis_chain = LLMChain(llm=llm, prompt=analysis_prompt)

# Analysis
analysis_response = analysis_chain.run(resume_text=resume_text)

# JSON Parsing
import json
analysis = json.loads(analysis_response)
```

##### 3. Test Question Generation
```python
# Test Generation Prompt
test_prompt = PromptTemplate(
    input_variables=["technical_skills", "experience_level", "key_projects", "test_type", "difficulty", "num_questions"],
    template=test_generation_template
)

# Test Chain
test_chain = LLMChain(llm=llm, prompt=test_prompt)

# Generation
questions_response = test_chain.run(
    technical_skills=technical_skills,
    experience_level=experience_level,
    key_projects=key_projects,
    test_type=test_type,
    difficulty=difficulty,
    num_questions=num_questions
)
```

##### 4. Interview Question Generation
```python
# Interview Prompt
interview_prompt = PromptTemplate(
    input_variables=["candidate_profile", "job_requirements", "interview_type", "num_questions"],
    template=interview_generation_template
)

# Interview Chain
interview_chain = LLMChain(llm=llm, prompt=interview_prompt)

# Generation
interview_response = interview_chain.run(
    candidate_profile=candidate_profile,
    job_requirements=job_requirements,
    interview_type=interview_type,
    num_questions=num_questions
)
```

### Embeddings API Integration

#### Text Embeddings
```python
from openai import OpenAI

def get_embeddings(text: str, model: str = "text-embedding-3-small") -> List[float]:
    client = OpenAI(api_key=OPENAI_API_KEY)
    response = client.embeddings.create(
        input=text,
        model=model
    )
    return response.data[0].embedding
```

#### Similarity Calculation
```python
import numpy as np

def calculate_similarity(embedding1: List[float], embedding2: List[float]) -> float:
    if not embedding1 or not embedding2 or len(embedding1) != len(embedding2):
        return 0.0
    
    a = np.array(embedding1)
    b = np.array(embedding2)
    
    dot_product = np.dot(a, b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    
    if norm_a == 0 or norm_b == 0:
        return 0.0
    
    return dot_product / (norm_a * norm_b)
```

### Error Handling & Rate Limiting

#### API Error Handling
```python
try:
    response = llm.invoke(prompt_text)
    if hasattr(response, 'content'):
        result = response.content
    elif hasattr(response, 'text'):
        result = response.text
    else:
        result = str(response)
except Exception as e:
    st.error(f"Error generating content: {str(e)}")
    return None
```

#### Rate Limiting Considerations
- **Token Limits**: Monitor token usage per request
- **Request Frequency**: Implement delays between requests
- **Error Recovery**: Retry logic for failed requests
- **Cost Management**: Track API usage and costs

---

## 🚀 Deployment & Configuration

### Environment Setup

#### Required Environment Variables
```bash
# .env file
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-3.5-turbo
DATABASE_PATH=career_platform.db
```

#### Python Dependencies
```txt
# requirements.txt
streamlit>=1.28.0
langchain>=0.1.0
langchain-openai>=0.0.5
openai>=1.0.0
python-dotenv>=1.0.0
PyPDF2>=3.0.0
pdfplumber>=0.9.0
python-docx>=0.8.11
numpy>=1.24.0
```

### Installation Steps

#### 1. Clone Repository
```bash
git clone <repository_url>
cd career-preparation-platform
```

#### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Environment Configuration
```bash
cp env_example.txt .env
# Edit .env file with your OpenAI API key
```

#### 5. Run Application
```bash
streamlit run app.py
```

### Configuration Options

#### Application Configuration
```python
# config.py
OPENAI_MODEL = "gpt-3.5-turbo"  # Model selection
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB file limit
ALLOWED_EXTENSIONS = ['.pdf', '.docx', '.doc', '.txt']
TEST_QUESTIONS_COUNT = 10  # Default test questions
INTERVIEW_QUESTIONS_COUNT = 10  # Default interview questions
```

#### Scoring Weights
```python
RESUME_SCORE_WEIGHTS = {
    "ats_compatibility": 0.4,
    "content_quality": 0.3,
    "formatting": 0.2,
    "keyword_density": 0.1
}

TEST_SCORE_WEIGHTS = {
    "correctness": 0.6,
    "completeness": 0.2,
    "clarity": 0.2
}

INTERVIEW_SCORE_WEIGHTS = {
    "content_quality": 0.4,
    "communication": 0.3,
    "confidence": 0.2,
    "relevance": 0.1
}
```

### Database Initialization

#### Automatic Setup
```python
# Database initialization happens automatically
from database import CareerPlatformDB
db = CareerPlatformDB()  # Creates tables if they don't exist
```

#### Manual Database Setup
```sql
-- Run these commands if manual setup is needed
CREATE TABLE resumes (...);
CREATE TABLE tests (...);
CREATE TABLE interviews (...);
CREATE TABLE job_descriptions (...);
```

### Performance Optimization

#### Caching Strategy
```python
# Streamlit caching for expensive operations
@st.cache_data
def get_embeddings(text: str) -> List[float]:
    # Embeddings calculation
    pass

@st.cache_data
def parse_resume(resume_text: str) -> Dict:
    # Resume parsing
    pass
```

#### Memory Management
```python
# Clear session state when needed
if st.button("Clear Session"):
    for key in st.session_state.keys():
        del st.session_state[key]
    st.rerun()
```

### Security Considerations

#### API Key Security
- Store API keys in environment variables
- Never commit API keys to version control
- Use .env files for local development
- Implement proper key rotation

#### Input Validation
```python
# File upload validation
if uploaded_file.size > MAX_FILE_SIZE:
    st.error(f"File size too large. Maximum: {MAX_FILE_SIZE / (1024*1024):.1f}MB")
    return

# Text input sanitization
def sanitize_input(text: str) -> str:
    return text.strip()[:1000]  # Limit length
```

#### Data Privacy
- Local database storage (no external data sharing)
- User data remains on local machine
- No personal information logging
- Secure file handling

---

## 📈 Future Enhancements

### Planned Features
1. **Voice Interview Support** - Audio recording and speech-to-text
2. **Advanced Analytics** - Detailed performance tracking
3. **Resume Templates** - Visual resume templates with formatting
4. **Job Board Integration** - Direct application to job postings
5. **Multi-language Support** - Internationalization
6. **Mobile App** - Native mobile application
7. **Team Collaboration** - Multi-user support
8. **Advanced AI Models** - GPT-4 integration when available

### Technical Improvements
1. **Database Migration** - PostgreSQL for production
2. **Caching Layer** - Redis for performance
3. **API Rate Limiting** - Advanced rate limiting
4. **Error Monitoring** - Comprehensive error tracking
5. **Performance Metrics** - Application monitoring
6. **Automated Testing** - Unit and integration tests
7. **CI/CD Pipeline** - Automated deployment
8. **Docker Support** - Containerization

---

## 🎯 Conclusion

The **Career Preparation Platform** represents a comprehensive solution for job seekers looking to enhance their career prospects. By combining AI-powered resume generation, intelligent test creation, and personalized interview simulation, the platform provides a complete career preparation ecosystem.

### Key Strengths
- **AI-Powered Intelligence** - Leverages advanced language models for quality content generation
- **Comprehensive Coverage** - Addresses all aspects of career preparation
- **User-Friendly Interface** - Intuitive Streamlit-based web application
- **Local Data Storage** - Privacy-focused with local database
- **Extensible Architecture** - Modular design for easy feature additions

### Technical Excellence
- **Robust Error Handling** - Comprehensive error management and recovery
- **Scalable Design** - Modular architecture supporting future growth
- **Performance Optimization** - Efficient algorithms and caching strategies
- **Security Focus** - Secure API key management and data handling

This platform demonstrates the power of combining modern AI technologies with practical career development needs, creating a valuable tool for job seekers in today's competitive market.

---

*This documentation provides a complete technical overview of the Career Preparation Platform. For additional support or questions, please refer to the codebase or contact the development team.*
