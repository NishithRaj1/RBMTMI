"""
Mock Test Module - Generate high-quality, interviewer-style questions based on resume or job description
"""
import streamlit as st
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from database import CareerPlatformDB
from utils import get_user_id, display_score, extract_text_from_file, parse_resume, get_embeddings, calculate_similarity
from config import OPENAI_API_KEY, OPENAI_MODEL, TEST_QUESTIONS_COUNT, TEST_SCORE_WEIGHTS, ALLOWED_EXTENSIONS, MAX_FILE_SIZE
import json
import random
import re
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class MockTestGenerator:
    """Handle high-quality mock test generation and evaluation"""
    
    def __init__(self):
        self.db = CareerPlatformDB()
        self.llm = ChatOpenAI(
            openai_api_key=OPENAI_API_KEY,
            model_name=OPENAI_MODEL,
            temperature=0.7
        )
    
    def analyze_resume_content(self, resume_struct: Dict) -> Dict:
        """Analyze resume to extract key technical areas and experience levels"""
        analysis = {
            'technical_skills': [],
            'experience_level': 'entry',
            'key_projects': [],
            'industries': [],
            'tools_technologies': []
        }
        
        if not resume_struct:
            return analysis
        
        # Extract technical skills
        skills = resume_struct.get('skills', [])
        if isinstance(skills, str):
            skills = [s.strip() for s in skills.split(',')]
        
        # Categorize skills
        technical_keywords = {
            'programming': ['python', 'java', 'javascript', 'c++', 'c#', 'go', 'rust', 'php', 'ruby', 'swift', 'kotlin'],
            'web': ['react', 'angular', 'vue', 'node.js', 'django', 'flask', 'spring', 'express', 'html', 'css'],
            'data': ['sql', 'nosql', 'mongodb', 'postgresql', 'mysql', 'redis', 'elasticsearch', 'pandas', 'numpy', 'tensorflow', 'pytorch'],
            'cloud': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins', 'gitlab'],
            'mobile': ['android', 'ios', 'react native', 'flutter', 'xamarin'],
            'devops': ['ci/cd', 'jenkins', 'gitlab', 'github actions', 'ansible', 'chef', 'puppet']
        }
        
        for skill in skills:
            skill_lower = skill.lower()
            for category, keywords in technical_keywords.items():
                if any(keyword in skill_lower for keyword in keywords):
                    analysis['technical_skills'].append({
                        'skill': skill,
                        'category': category
                    })
                    break
        
        # Determine experience level based on years and seniority indicators
        experiences = resume_struct.get('experiences', [])
        if experiences:
            seniority_indicators = ['senior', 'lead', 'principal', 'architect', 'manager', 'director']
            years_mentioned = 0
            
            for exp in experiences:
                if isinstance(exp, dict):
                    title = exp.get('title', '').lower()
                    if any(indicator in title for indicator in seniority_indicators):
                        analysis['experience_level'] = 'senior'
                    
                    # Count years from dates
                    start_date = exp.get('start', '')
                    end_date = exp.get('end', '')
                    if start_date and end_date:
                        try:
                            start_year = int(re.findall(r'\d{4}', start_date)[0])
                            end_year = int(re.findall(r'\d{4}', end_date)[0])
                            years_mentioned += (end_year - start_year)
                        except:
                            pass
            
            if years_mentioned > 5:
                analysis['experience_level'] = 'senior'
            elif years_mentioned > 2:
                analysis['experience_level'] = 'mid'
        
        # Extract key projects
        projects = resume_struct.get('projects', [])
        if projects:
            for project in projects:
                if isinstance(project, dict):
                    analysis['key_projects'].append({
                        'name': project.get('name', ''),
                        'description': project.get('description', ''),
                        'technologies': project.get('technologies', [])
                    })
        
        return analysis
    
    def analyze_job_description(self, jd_text: str) -> Dict:
        """Analyze job description to extract core requirements and responsibilities"""
        analysis = {
            'core_skills': [],
            'responsibilities': [],
            'experience_required': 'entry',
            'key_technologies': [],
            'industry': 'general'
        }
        
        if not jd_text:
            return analysis
        
        # Extract technical skills from JD
        technical_patterns = [
            r'\b(?:Python|Java|JavaScript|C\+\+|C#|Go|Rust|PHP|Ruby|Swift|Kotlin)\b',
            r'\b(?:React|Angular|Vue|Node\.js|Django|Flask|Spring|Express)\b',
            r'\b(?:SQL|NoSQL|MongoDB|PostgreSQL|MySQL|Redis|Elasticsearch)\b',
            r'\b(?:AWS|Azure|GCP|Docker|Kubernetes|Terraform|Jenkins)\b',
            r'\b(?:Machine Learning|AI|Data Science|Analytics|TensorFlow|PyTorch)\b'
        ]
        
        for pattern in technical_patterns:
            matches = re.findall(pattern, jd_text, re.IGNORECASE)
            analysis['core_skills'].extend(matches)
        
        # Extract experience requirements
        experience_patterns = [
            r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',
            r'(?:senior|lead|principal|architect|manager)',
            r'(?:entry|junior|mid|senior)\s*level'
        ]
        
        for pattern in experience_patterns:
            matches = re.findall(pattern, jd_text, re.IGNORECASE)
            if matches:
                if 'senior' in jd_text.lower() or 'lead' in jd_text.lower():
                    analysis['experience_required'] = 'senior'
                elif 'mid' in jd_text.lower() or 'intermediate' in jd_text.lower():
                    analysis['experience_required'] = 'mid'
                break
        
        # Extract responsibilities
        responsibility_sections = re.findall(
            r'(?:responsibilities?|what you\'ll do|key duties?)[:\s]*\n?(.*?)(?=\n\s*(?:requirements|qualifications|benefits|\n\n|\Z))',
            jd_text, re.DOTALL | re.IGNORECASE
        )
        
        if responsibility_sections:
            responsibilities = re.split(r'[•\-\*]\s*', responsibility_sections[0])
            analysis['responsibilities'] = [r.strip() for r in responsibilities if r.strip()]
        
        return analysis
    
    def generate_interviewer_style_questions(self, resume_analysis: Dict, jd_analysis: Dict, 
                                           num_questions: int, difficulty: str, focus_areas: List[str]) -> List[Dict]:
        """Generate high-quality, interviewer-style questions"""
        
        # Create the enhanced prompt template
        question_generation_prompt = PromptTemplate(
            input_variables=["resume_analysis", "jd_analysis", "num_questions", "difficulty", "focus_areas"],
            template="""
            You are an expert technical interviewer creating {num_questions} high-quality, interviewer-style questions for a {difficulty} level candidate.

            CANDIDATE PROFILE:
            Technical Skills: {technical_skills}
            Experience Level: {experience_level}
            Key Projects: {key_projects}
            
            JOB REQUIREMENTS:
            Core Skills Required: {core_skills}
            Responsibilities: {responsibilities}
            Experience Required: {experience_required}
            Focus Areas: {focus_areas}
            
            INSTRUCTIONS:
            1. Create questions that test DEEP UNDERSTANDING, not memorization
            2. Focus on CONCEPTUAL knowledge and PRACTICAL application
            3. Ask "WHY" and "HOW" questions, not "WHAT" questions
            4. Include scenario-based questions that relate to real work situations
            5. For MCQ questions, create PLAUSIBLE distractors that reflect common misconceptions
            6. Avoid trivial questions or obvious wrong answers
            
            QUESTION TYPES TO INCLUDE:
            - Conceptual understanding (e.g., "Explain the difference between X and Y")
            - Practical application (e.g., "How would you handle situation X?")
            - Problem-solving (e.g., "What would you do if X happened?")
            - Architecture/Design (e.g., "How would you design a system for X?")
            - Code interpretation (e.g., "What does this code do and why might it fail?")
            
            FORMAT EACH QUESTION AS:
            {{
                "question_id": 1,
                "question_text": "Your interviewer-style question here",
                "type": "mcq|short|code",
                "options": ["A. Option 1", "B. Option 2", "C. Option 3", "D. Option 4"] (if mcq),
                "correct_option": "A" (if mcq),
                "answer_explanation": "Detailed explanation of why this is correct and why others are wrong",
                "hint": "Helpful hint for answering this type of question",
                "difficulty": "easy|medium|hard",
                "topic": "Main topic this question covers"
            }}
            
            QUALITY REQUIREMENTS:
            - Each question must test understanding, not recall
            - MCQ distractors must be plausible but incorrect for realistic reasons
            - Include at least one distractor that represents a common misconception
            - Provide detailed explanations that help learning
            - Questions should be progressively challenging within the difficulty level
            
            Generate exactly {num_questions} questions in JSON format.
            """
        )
        
        try:
            # Prepare the prompt
            prompt_text = question_generation_prompt.format(
                num_questions=num_questions,
                difficulty=difficulty,
                technical_skills=json.dumps(resume_analysis.get('technical_skills', [])),
                experience_level=resume_analysis.get('experience_level', 'entry'),
                key_projects=json.dumps(resume_analysis.get('key_projects', [])),
                core_skills=json.dumps(jd_analysis.get('core_skills', [])),
                responsibilities=json.dumps(jd_analysis.get('responsibilities', [])),
                experience_required=jd_analysis.get('experience_required', 'entry'),
                focus_areas=json.dumps(focus_areas or [])
            )
            
            # Generate questions
            response = self.llm.invoke(prompt_text)
            if hasattr(response, 'content'):
                questions_text = response.content
            elif hasattr(response, 'text'):
                questions_text = response.text
            else:
                questions_text = str(response)
            
            # Parse the JSON response
            questions = self._parse_questions_json(questions_text)
            
            # Validate and enhance questions
            validated_questions = self._validate_and_enhance_questions(questions)
            
            return validated_questions
            
        except Exception as e:
            st.error(f"Error generating questions: {str(e)}")
            return []
    
    def _parse_questions_json(self, questions_text: str) -> List[Dict]:
        """Parse JSON response from LLM"""
        try:
            # Clean the text first
            cleaned_text = questions_text.strip()
            
            # Try to extract JSON array from the response
            json_match = re.search(r'\[.*\]', cleaned_text, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                # Fix common JSON issues
                json_str = json_str.replace('",\n]', '"]')  # Remove trailing comma
                json_str = json_str.replace('",\n}', '"}')  # Remove trailing comma in objects
                questions = json.loads(json_str)
                return questions
            
            # Try to extract individual question objects (handle nested objects)
            questions = []
            
            # Find all JSON objects in the text
            brace_count = 0
            start_pos = -1
            current_obj = ""
            
            for i, char in enumerate(cleaned_text):
                if char == '{':
                    if brace_count == 0:
                        start_pos = i
                    brace_count += 1
                elif char == '}':
                    brace_count -= 1
                    if brace_count == 0 and start_pos != -1:
                        # Found complete object
                        current_obj = cleaned_text[start_pos:i+1]
                        try:
                            question = json.loads(current_obj)
                            questions.append(question)
                        except json.JSONDecodeError:
                            continue
                        start_pos = -1
                        current_obj = ""
            
            if questions:
                return questions
            
            # Fallback: try to parse the entire response
            questions = json.loads(cleaned_text)
            return questions
        except json.JSONDecodeError as e:
            print(f"JSON parsing error: {e}")
            print(f"Problematic text: {questions_text[:500]}...")
            # If JSON parsing fails, try to extract questions manually
            return self._extract_questions_manually(questions_text)
    
    def _extract_questions_manually(self, text: str) -> List[Dict]:
        """Fallback method to extract questions from text"""
        questions = []
        lines = text.split('\n')
        current_question = {}
        
        for line in lines:
            line = line.strip()
            if line.startswith('"question_text"'):
                if current_question:
                    questions.append(current_question)
                current_question = {}
                # Extract question text
                question_text = line.split(':', 1)[1].strip().strip('"')
                current_question['question_text'] = question_text
            elif line.startswith('"type"'):
                q_type = line.split(':', 1)[1].strip().strip('"')
                current_question['type'] = q_type
            elif line.startswith('"options"'):
                # Extract options array
                options_text = line.split(':', 1)[1].strip()
                if options_text.startswith('['):
                    # Multi-line options
                    options = []
                    line_idx = lines.index(line)
                    for opt_line in lines[line_idx+1:]:
                        opt_line = opt_line.strip()
                        if opt_line.startswith('"') and opt_line.endswith('",'):
                            options.append(opt_line.strip('",'))
                        elif opt_line.startswith('"') and opt_line.endswith('"'):
                            options.append(opt_line.strip('"'))
                        elif opt_line == ']' or opt_line == '],':
                            break
                    current_question['options'] = options
                else:
                    # Single line options
                    try:
                        options = json.loads(options_text)
                        current_question['options'] = options
                    except:
                        current_question['options'] = []
        
        if current_question:
            questions.append(current_question)
        
        return questions
    
    def _validate_and_enhance_questions(self, questions: List[Dict]) -> List[Dict]:
        """Validate and enhance generated questions"""
        validated_questions = []
        
        for i, question in enumerate(questions):
            # Ensure required fields
            if not question.get('question_text'):
                continue
            
            # Set question ID
            question['question_id'] = i + 1
            
            # Ensure type is set
            if not question.get('type'):
                question['type'] = 'mcq'
            
            # Validate MCQ questions
            if question['type'] == 'mcq':
                if not question.get('options') or len(question['options']) < 4:
                    # Generate options if missing
                    question['options'] = self._generate_mcq_options(question['question_text'])
                
                if not question.get('correct_option'):
                    question['correct_option'] = 'A'  # Default to first option
            
            # Ensure explanation exists
            if not question.get('answer_explanation'):
                question['answer_explanation'] = "This question tests your understanding of the topic. Review the concepts and try again."
            
            # Ensure hint exists
            if not question.get('hint'):
                question['hint'] = "Think about the practical application and common use cases."
            
            # Ensure difficulty is set
            if not question.get('difficulty'):
                question['difficulty'] = 'medium'
            
            # Ensure topic is set
            if not question.get('topic'):
                question['topic'] = 'General'
            
            validated_questions.append(question)
        
        return validated_questions
    
    def _generate_mcq_options(self, question_text: str) -> List[str]:
        """Generate MCQ options for a question"""
        # This is a fallback method - in practice, the LLM should generate proper options
        return [
            "A. Option A",
            "B. Option B", 
            "C. Option C",
            "D. Option D"
        ]
    
    def _generate_question_feedback(self, question: Dict, user_answer: str, correct_answer: str, is_correct: bool) -> str:
        """Generate feedback for individual question"""
        if is_correct:
            return f"Correct! {question.get('answer_explanation', '')}"
        else:
            return f"Incorrect. The correct answer is {correct_answer}. {question.get('answer_explanation', '')}"
    
    def _generate_overall_feedback(self, questions: List[Dict], user_answers: List[str], correct_answers: List[str], score: float) -> str:
        """Generate overall test feedback"""
        if score >= 80:
            return "Excellent performance! You demonstrate strong understanding of the topics and can apply concepts effectively."
        elif score >= 60:
            return "Good performance with room for improvement. Focus on understanding the underlying concepts and practical applications."
        else:
            return "Consider reviewing the fundamental concepts and practicing more. Focus on understanding 'why' and 'how' rather than just 'what'."
    
    def _identify_improvement_areas(self, per_question_feedback: List[Dict]) -> List[str]:
        """Identify areas for improvement based on incorrect answers"""
        improvement_areas = []
        for feedback in per_question_feedback:
            if feedback['score'] == 0:
                improvement_areas.extend(feedback['improvement_areas'])
        return list(set(improvement_areas))
    
    def run(self):
        """Main Streamlit interface for mock test generation and taking"""
        st.title("📝 Mock Test")
        
        # Test source selection
        st.subheader("Select Test Source")
        source_type = st.radio(
            "Choose how to generate your test:",
            ["Use Existing Resume", "Upload Resume", "Upload Job Description", "Use Both Resume & JD"]
        )
        
        resume_struct = None
        jd_text = None
        
        if source_type == "Use Existing Resume":
            # Get latest resume from database
            user_id = get_user_id()
            resume_data = self.db.get_resume(user_id)
            if resume_data and resume_data.get('parsed_struct'):
                resume_struct = resume_data['parsed_struct']
                st.success("Using your latest resume")
            else:
                st.warning("No resume found. Please create or upload a resume first.")
                return
        
        elif source_type == "Upload Resume":
            uploaded_file = st.file_uploader("Upload Resume", type=['pdf', 'docx', 'txt'])
            if uploaded_file:
                resume_text = extract_text_from_file(uploaded_file)
                if resume_text:
                    resume_struct = parse_resume(resume_text=resume_text)
                    st.success("Resume uploaded and parsed successfully")
        
        elif source_type == "Upload Job Description":
            jd_text = st.text_area("Paste Job Description", height=200)
            if jd_text:
                st.success("Job description loaded")
        
        elif source_type == "Use Both Resume & JD":
            # Get resume
            user_id = get_user_id()
            resume_data = self.db.get_resume(user_id)
            if resume_data and resume_data.get('parsed_struct'):
                resume_struct = resume_data['parsed_struct']
                st.success("Using your latest resume")
            else:
                st.warning("No resume found. Please create or upload a resume first.")
                return
            
            # Get JD
            jd_text = st.text_area("Paste Job Description", height=200)
            if not jd_text:
                st.warning("Please provide a job description")
                return
        
        # Test configuration
        if resume_struct or jd_text:
            st.subheader("Test Configuration")
            
            col1, col2 = st.columns(2)
            with col1:
                num_questions = st.slider("Number of Questions", 5, 20, 10)
                difficulty = st.selectbox("Difficulty", ["easy", "medium", "hard", "mixed"])
            
            with col2:
                time_limit = st.slider("Time Limit (minutes)", 15, 60, 30)
                focus_areas = st.multiselect(
                    "Focus Areas (optional)",
                    ["Technical Skills", "Problem Solving", "System Design", "Behavioral", "General"]
                )
            
            if st.button("Generate Test", type="primary"):
                with st.spinner("Generating test questions..."):
                    test_id = generate_mock_test(
                        resume_struct=resume_struct,
                        jd_text=jd_text,
                        num_questions=num_questions,
                        difficulty=difficulty,
                        focus_areas=focus_areas,
                        time_limit_minutes=time_limit
                    )
                
                if test_id:
                    st.session_state['current_test_id'] = test_id
                    st.success(f"Test generated successfully! Test ID: {test_id}")
                    st.rerun()
                else:
                    st.error("Failed to generate test. Please try again.")
        
        # Take test if one is available
        if 'current_test_id' in st.session_state:
            self._display_test_interface(st.session_state['current_test_id'])
    
    def _display_test_interface(self, test_id: int):
        """Display the test interface for taking the test"""
        st.subheader("Take Your Test")
        
        # Get test data
        user_id = get_user_id()
        test_data = self.db.get_test(user_id, test_id)
        
        if not test_data:
            st.error("Test not found")
            return
        
        questions = test_data.get('questions', [])
        if not questions:
            st.error("No questions found in test")
            return
        
        # Display questions
        user_answers = {}
        
        with st.form("test_form"):
            for i, question in enumerate(questions):
                st.write(f"**Q{i+1}:** {question.get('question_text', '')}")
                
                if question.get('type') == 'mcq':
                    options = question.get('options', [])
                    if options:
                        selected = st.radio(
                            f"Select an option for Q{i+1}",
                            options,
                            key=f"q_{i}"
                        )
                        user_answers[i] = selected.split('.')[0] if selected else ''
                else:
                    answer = st.text_area(
                        f"Your answer for Q{i+1}",
                        key=f"q_{i}",
                        height=100
                    )
                    user_answers[i] = answer
            
            submitted = st.form_submit_button("Submit Test")
            
            if submitted:
                # Grade the test
                with st.spinner("Grading your test..."):
                    answers_list = [user_answers.get(i, '') for i in range(len(questions))]
                    results = grade_mock_test(test_id, answers_list)
                
                if results:
                    st.success(f"Test completed! Your score: {results['score']:.1f}%")
                    
                    # Display detailed results
                    st.subheader("Detailed Results")
                    
                    for i, feedback in enumerate(results['per_question_feedback']):
                        with st.expander(f"Question {i+1} - Score: {feedback['score']}"):
                            st.write(f"**Comments:** {feedback['comments']}")
                            if feedback.get('improvement_areas'):
                                st.write(f"**Improvement Areas:** {', '.join(feedback['improvement_areas'])}")
                    
                    st.subheader("Overall Feedback")
                    st.write(results['overall_feedback'])
                    
                    if results.get('improvement_areas'):
                        st.subheader("Key Improvement Areas")
                        for area in results['improvement_areas']:
                            st.write(f"• {area}")
                    
                    # Clear test from session
                    if 'current_test_id' in st.session_state:
                        del st.session_state['current_test_id']

def generate_mock_test(resume_struct=None, jd_text=None, num_questions=10, difficulty='mixed', 
                      focus_areas=None, time_limit_minutes=30) -> int:
    """
    Generate high-quality mock test - callable from Streamlit
    
    Args:
        resume_struct: Parsed resume structure
        jd_text: Job description text
        num_questions: Number of questions to generate
        difficulty: Difficulty level ('easy', 'medium', 'hard', 'mixed')
        focus_areas: List of focus areas
        time_limit_minutes: Time limit in minutes
        
    Returns:
        test_id: ID of the generated test
    """
    generator = MockTestGenerator()
    user_id = get_user_id()
    
    # Analyze resume and JD
    resume_analysis = generator.analyze_resume_content(resume_struct) if resume_struct else {}
    jd_analysis = generator.analyze_job_description(jd_text) if jd_text else {}
    
    # Generate questions
    questions = generator.generate_interviewer_style_questions(
        resume_analysis, jd_analysis, num_questions, difficulty, focus_areas
    )
    
    if not questions:
        return None
    
    # Save test to database
    test_data = {
        'test_type': 'Mock Test',
        'difficulty': difficulty,
        'questions': questions,
        'user_answers': [],
        'correct_answers': [q.get('correct_option', '') for q in questions],
        'score': 0.0,
        'feedback': '',
        'per_question_feedback': [],
        'improvement_areas': [],
        'time_limit': time_limit_minutes,
        'resume_analysis': resume_analysis,
        'jd_analysis': jd_analysis
    }
    
    test_id = generator.db.save_test(user_id, test_data)
    return test_id

def grade_mock_test(test_id: int, user_answers: List[str]) -> Dict:
    """
    Grade mock test with detailed feedback - callable from Streamlit
    
    Args:
        test_id: ID of the test to grade
        user_answers: List of user answers
        
    Returns:
        Dict with grading results
    """
    generator = MockTestGenerator()
    user_id = get_user_id()
    
    # Get test from database
    test_data = generator.db.get_test(user_id, test_id)
    if not test_data:
        return {"error": "Test not found"}
    
    questions = test_data['questions']
    correct_answers = test_data['correct_answers']
    
    # Grade each question
    per_question_feedback = []
    total_score = 0
    
    for i, question in enumerate(questions):
        user_answer = user_answers[i] if i < len(user_answers) else ''
        correct_answer = correct_answers[i]
        
        is_correct = user_answer == correct_answer
        question_score = 1 if is_correct else 0
        total_score += question_score
        
        # Generate detailed feedback
        feedback = generator._generate_question_feedback(question, user_answer, correct_answer, is_correct)
        
        per_question_feedback.append({
            'question_id': question.get('question_id', i+1),
            'score': question_score,
            'comments': feedback,
            'improvement_areas': [question.get('topic', 'General')] if not is_correct else []
        })
        
        # Calculate final score
        final_score = (total_score / len(questions)) * 100
        
    # Generate overall feedback
    overall_feedback = generator._generate_overall_feedback(questions, user_answers, correct_answers, final_score)
    
    # Identify improvement areas
    improvement_areas = generator._identify_improvement_areas(per_question_feedback)
    
    return {
            'score': final_score,
        'per_question_feedback': per_question_feedback,
        'overall_feedback': overall_feedback,
        'improvement_areas': improvement_areas
    }

def generate_preview_for_frontend(test_id: int) -> Dict:
    """
    Generate test preview for frontend rendering
    
    Args:
        test_id: ID of the test
        
    Returns:
        Dict with test data ready for frontend
    """
    generator = MockTestGenerator()
    user_id = get_user_id()
    
    test_data = generator.db.get_test(user_id, test_id)
    if not test_data:
        return {"error": "Test not found"}
    
    return {
        'test_id': test_id,
        'questions': test_data['questions'],
        'time_limit': test_data.get('time_limit', 30),
        'difficulty': test_data.get('difficulty', 'mixed'),
        'scoring_weights': {
            'correctness': 0.6,
            'completeness': 0.2,
            'clarity': 0.2
        }
    }

def simulate_interviewer_style_example() -> Dict:
    """
    Provide a sample interviewer-style question for demonstration
    
    Returns:
        Dict with sample question and scoring example
    """
    return {
        'sample_question': {
            'question_id': 1,
            'question_text': 'You mentioned experience with microservices architecture. How would you handle data consistency across multiple services when a user places an order that involves inventory, payment, and shipping services?',
            'type': 'short',
            'hint': 'Consider distributed transactions, event-driven architecture, and eventual consistency patterns.',
            'sample_answer_points': [
                'Event-driven architecture with message queues',
                'Saga pattern for distributed transactions',
                'Eventual consistency with compensation',
                'Idempotency for retry mechanisms',
                'Monitoring and observability'
            ],
            'difficulty': 'hard',
            'topic': 'System Design'
        },
        'scoring_example': {
            'excellent_answer': 'Mentions event-driven architecture, saga pattern, and compensation - Score: 9/10',
            'good_answer': 'Discusses message queues and eventual consistency - Score: 7/10',
            'basic_answer': 'Mentions database transactions only - Score: 4/10'
        }
    }

# Legacy methods for backward compatibility

def main():
    """Main function for standalone execution"""
    # This is a placeholder - the actual implementation would use the new functions
    st.title("📝 Enhanced Mock Test")
    st.write("This module has been completely rewritten with interviewer-style questions.")
    
    # Show sample question
    sample = simulate_interviewer_style_example()
    st.subheader("Sample Interviewer-Style Question")
    st.write(sample['sample_question']['question_text'])
    st.write("**Hint:**", sample['sample_question']['hint'])
    st.write("**Sample Answer Points:**")
    for point in sample['sample_question']['sample_answer_points']:
        st.write(f"• {point}")

if __name__ == "__main__":
    main()