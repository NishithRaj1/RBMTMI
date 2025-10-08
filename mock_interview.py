"""
Mock Interview Module - Generate high-quality, personalized interview questions with comprehensive evaluation
"""
import streamlit as st
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from database import CareerPlatformDB
from utils import get_user_id, display_score, extract_text_from_file, parse_resume, get_embeddings, calculate_similarity
from config import OPENAI_API_KEY, OPENAI_MODEL, INTERVIEW_QUESTIONS_COUNT, INTERVIEW_TIME_PER_QUESTION
import json
import re
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class MockInterviewConductor:
    """Handle high-quality mock interview generation and evaluation"""
    
    def __init__(self):
        self.db = CareerPlatformDB()
        self.llm = ChatOpenAI(
            openai_api_key=OPENAI_API_KEY,
            model_name=OPENAI_MODEL,
            temperature=0.7
        )
    
    def analyze_interview_context(self, resume_struct: Dict, jd_text: str, interview_type: str) -> Dict:
        """Analyze resume and JD to create interview context"""
        context = {
            'candidate_profile': {},
            'job_requirements': {},
            'interview_focus': [],
            'difficulty_level': 'medium'
        }
        
        # Analyze candidate profile
        if resume_struct:
            context['candidate_profile'] = {
                'experience_level': self._determine_experience_level(resume_struct),
                'technical_skills': resume_struct.get('skills', []),
                'key_projects': resume_struct.get('projects', []),
                'work_experience': resume_struct.get('experiences', []),
                'education': resume_struct.get('education', [])
            }
        
        # Analyze job requirements
        if jd_text:
            context['job_requirements'] = {
                'required_skills': self._extract_required_skills(jd_text),
                'responsibilities': self._extract_responsibilities(jd_text),
                'experience_level': self._extract_required_experience(jd_text),
                'industry': self._determine_industry(jd_text)
            }
        
        # Determine interview focus based on type
        if interview_type == 'technical':
            context['interview_focus'] = ['technical_skills', 'problem_solving', 'system_design']
        elif interview_type == 'behavioral':
            context['interview_focus'] = ['leadership', 'teamwork', 'conflict_resolution', 'achievements']
        elif interview_type == 'mixed':
            context['interview_focus'] = ['technical_skills', 'behavioral', 'problem_solving', 'cultural_fit']
        else:
            context['interview_focus'] = ['general', 'experience', 'motivation']
        
        return context
    
    def _determine_experience_level(self, resume_struct: Dict) -> str:
        """Determine candidate's experience level"""
        experiences = resume_struct.get('experiences', [])
        if not experiences:
            return 'entry'
        
        # Look for seniority indicators
        seniority_keywords = ['senior', 'lead', 'principal', 'architect', 'manager', 'director']
        for exp in experiences:
            if isinstance(exp, dict):
                title = exp.get('title', '').lower()
                if any(keyword in title for keyword in seniority_keywords):
                    return 'senior'
        
        # Count years of experience
        total_years = 0
        for exp in experiences:
            if isinstance(exp, dict):
                start_date = exp.get('start', '')
                end_date = exp.get('end', '')
                if start_date and end_date:
                    try:
                        start_year = int(re.findall(r'\d{4}', start_date)[0])
                        end_year = int(re.findall(r'\d{4}', end_date)[0])
                        total_years += (end_year - start_year)
                    except:
                        pass
        
        if total_years > 5:
            return 'senior'
        elif total_years > 2:
            return 'mid'
        else:
            return 'entry'
    
    def _extract_required_skills(self, jd_text: str) -> List[str]:
        """Extract required skills from job description"""
        skills = []
        
        # Technical skills patterns
        technical_patterns = [
            r'\b(?:Python|Java|JavaScript|C\+\+|C#|Go|Rust|PHP|Ruby|Swift|Kotlin)\b',
            r'\b(?:React|Angular|Vue|Node\.js|Django|Flask|Spring|Express)\b',
            r'\b(?:SQL|NoSQL|MongoDB|PostgreSQL|MySQL|Redis|Elasticsearch)\b',
            r'\b(?:AWS|Azure|GCP|Docker|Kubernetes|Terraform|Jenkins)\b',
            r'\b(?:Machine Learning|AI|Data Science|Analytics|TensorFlow|PyTorch)\b'
        ]
        
        for pattern in technical_patterns:
            matches = re.findall(pattern, jd_text, re.IGNORECASE)
            skills.extend(matches)
        
        return list(set(skills))
    
    def _extract_responsibilities(self, jd_text: str) -> List[str]:
        """Extract key responsibilities from job description"""
        responsibilities = []
        
        # Extract responsibility sections
        responsibility_sections = re.findall(
            r'(?:responsibilities?|what you\'ll do|key duties?)[:\s]*\n?(.*?)(?=\n\s*(?:requirements|qualifications|benefits|\n\n|\Z))',
            jd_text, re.DOTALL | re.IGNORECASE
        )
        
        if responsibility_sections:
            responsibility_text = responsibility_sections[0]
            # Split by bullet points
            bullet_points = re.split(r'[•\-\*]\s*', responsibility_text)
            responsibilities = [bp.strip() for bp in bullet_points if bp.strip()]
        
        return responsibilities
    
    def _extract_required_experience(self, jd_text: str) -> str:
        """Extract required experience level from job description"""
        jd_lower = jd_text.lower()
        
        if 'senior' in jd_lower or 'lead' in jd_lower or 'principal' in jd_lower:
            return 'senior'
        elif 'mid' in jd_lower or 'intermediate' in jd_lower:
            return 'mid'
        else:
            return 'entry'
    
    def _determine_industry(self, jd_text: str) -> str:
        """Determine industry from job description"""
        industry_keywords = {
            'fintech': ['financial', 'banking', 'fintech', 'payment', 'trading'],
            'healthcare': ['healthcare', 'medical', 'pharma', 'clinical'],
            'ecommerce': ['ecommerce', 'retail', 'shopping', 'marketplace'],
            'saas': ['saas', 'software as a service', 'cloud', 'platform'],
            'gaming': ['gaming', 'game', 'entertainment', 'mobile games'],
            'ai_ml': ['artificial intelligence', 'machine learning', 'ai', 'ml', 'data science']
        }
        
        jd_lower = jd_text.lower()
        for industry, keywords in industry_keywords.items():
            if any(keyword in jd_lower for keyword in keywords):
                return industry
        
        return 'general'
    
    def generate_interview_questions(self, context: Dict, num_questions: int, difficulty: str) -> List[Dict]:
        """Generate high-quality interview questions"""
        
        # Create the interview question generation prompt
        interview_prompt = PromptTemplate(
            input_variables=["context", "num_questions", "difficulty"],
            template="""
            You are an expert interviewer conducting a {difficulty} level interview. Generate {num_questions} personalized, high-quality interview questions.

            CANDIDATE PROFILE:
            Experience Level: {experience_level}
            Technical Skills: {technical_skills}
            Key Projects: {key_projects}
            Work Experience: {work_experience}
            
            JOB REQUIREMENTS:
            Required Skills: {required_skills}
            Responsibilities: {responsibilities}
            Experience Required: {experience_required}
            Industry: {industry}
            
            INTERVIEW FOCUS: {interview_focus}
            
            INSTRUCTIONS:
            1. Create questions that are PERSONALIZED to the candidate's background
            2. Mix behavioral, technical, and situational questions
            3. Include at least one system design/architecture question if technical role
            4. Use STAR format for behavioral questions
            5. Ask follow-up questions that probe deeper understanding
            6. Make questions relevant to the specific role and industry
            
            QUESTION TYPES TO INCLUDE:
            - Behavioral (STAR format): "Tell me about a time when..."
            - Technical: "How would you approach..." or "Explain the difference between..."
            - Situational: "What would you do if..." or "How would you handle..."
            - System Design: "Design a system for..." (if technical role)
            - Cultural Fit: "How do you work in a team?" or "What motivates you?"
            
            FORMAT EACH QUESTION AS:
            {{
                "q_id": 1,
                "q_text": "Your personalized interview question here",
                "prompt_hint": "What the interviewer is looking for",
                "answering_tips": "How to structure your answer",
                "sample_answer_points": ["Key point 1", "Key point 2", "Key point 3"],
                "expected_keywords_or_points": ["keyword1", "keyword2", "concept1"],
                "question_type": "behavioral|technical|situational|system_design|cultural",
                "difficulty": "easy|medium|hard",
                "follow_up_questions": ["Follow-up question 1", "Follow-up question 2"]
            }}
            
            QUALITY REQUIREMENTS:
            - Questions must be specific to the candidate's background
            - Include concrete examples from their experience when possible
            - Provide clear guidance on what good answers look like
            - Include follow-up questions to probe deeper
            - Make questions progressively challenging
            
            Generate exactly {num_questions} questions in JSON format.
            """
        )
        
        try:
            # Prepare the prompt
            prompt_text = interview_prompt.format(
                context=context,
                num_questions=num_questions,
                difficulty=difficulty,
                experience_level=context['candidate_profile'].get('experience_level', 'entry'),
                technical_skills=json.dumps(context['candidate_profile'].get('technical_skills', [])),
                key_projects=json.dumps(context['candidate_profile'].get('key_projects', [])),
                work_experience=json.dumps(context['candidate_profile'].get('work_experience', [])),
                required_skills=json.dumps(context['job_requirements'].get('required_skills', [])),
                responsibilities=json.dumps(context['job_requirements'].get('responsibilities', [])),
                experience_required=context['job_requirements'].get('experience_level', 'entry'),
                industry=context['job_requirements'].get('industry', 'general'),
                interview_focus=json.dumps(context['interview_focus'])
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
            st.error(f"Error generating interview questions: {str(e)}")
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
            print(f"Interview JSON parsing error: {e}")
            print(f"Problematic text: {questions_text[:500]}...")
            # If JSON parsing fails, return empty list
            return []
    
    def _validate_and_enhance_questions(self, questions: List[Dict]) -> List[Dict]:
        """Validate and enhance generated questions"""
        validated_questions = []
        
        for i, question in enumerate(questions):
            # Ensure required fields
            if not question.get('q_text'):
                continue
            
            # Set question ID
            question['q_id'] = i + 1
            
            # Ensure question type is set
            if not question.get('question_type'):
                question['question_type'] = 'behavioral'
            
            # Ensure prompt hint exists
            if not question.get('prompt_hint'):
                question['prompt_hint'] = "The interviewer is looking for specific examples and clear explanations."
            
            # Ensure answering tips exist
            if not question.get('answering_tips'):
                question['answering_tips'] = "Use the STAR method: Situation, Task, Action, Result."
            
            # Ensure sample answer points exist
            if not question.get('sample_answer_points'):
                question['sample_answer_points'] = [
                    "Provide specific examples",
                    "Explain your thought process",
                    "Highlight the impact of your actions"
                ]
            
            # Ensure expected keywords exist
            if not question.get('expected_keywords_or_points'):
                question['expected_keywords_or_points'] = ['experience', 'skills', 'results']
            
            # Ensure difficulty is set
            if not question.get('difficulty'):
                question['difficulty'] = 'medium'
            
            # Ensure follow-up questions exist
            if not question.get('follow_up_questions'):
                question['follow_up_questions'] = [
                    "Can you tell me more about that?",
                    "What was the outcome?"
                ]
            
            validated_questions.append(question)
        
        return validated_questions
    
    def transcribe_audio(self, audio_blob) -> str:
        """Transcribe audio to text using speech recognition"""
        try:
            import speech_recognition as sr
            import io
            
            # Initialize recognizer
            r = sr.Recognizer()
            
            # Convert audio blob to audio data
            audio_data = io.BytesIO(audio_blob)
            
            # Use speech recognition
            with sr.AudioFile(audio_data) as source:
                audio = r.record(source)
                text = r.recognize_google(audio)
                return text
                
        except ImportError:
            return "Speech recognition not available. Please install speech_recognition package."
        except Exception as e:
            return f"Transcription error: {str(e)}"
    
    def evaluate_interview_answer(self, question: Dict, answer: str) -> Dict:
        """Evaluate a single interview answer using comprehensive rubric"""
        
        # Get expected keywords and points
        expected_keywords = question.get('expected_keywords_or_points', [])
        sample_points = question.get('sample_answer_points', [])
        
        # Calculate content match score (0-40)
        content_score = self._calculate_content_match(answer, expected_keywords, sample_points)
        
        # Calculate structure score (0-20)
        structure_score = self._calculate_structure_score(answer, question.get('question_type', 'behavioral'))
        
        # Calculate depth and correctness score (0-30)
        depth_score = self._calculate_depth_score(answer, question)
        
        # Calculate communication score (0-10)
        communication_score = self._calculate_communication_score(answer)
        
        # Calculate overall score
        overall_score = content_score + structure_score + depth_score + communication_score
        
        # Generate feedback
        feedback = self._generate_answer_feedback(question, answer, overall_score, {
            'content': content_score,
            'structure': structure_score,
            'depth': depth_score,
            'communication': communication_score
        })
        
        return {
            'score': overall_score,
            'content_score': content_score,
            'structure_score': structure_score,
            'depth_score': depth_score,
            'communication_score': communication_score,
            'feedback': feedback,
            'improvement_suggestions': self._generate_improvement_suggestions(question, answer, overall_score)
        }
    
    def _calculate_content_match(self, answer: str, expected_keywords: List[str], sample_points: List[str]) -> float:
        """Calculate content match score based on expected keywords and points"""
        if not answer or not expected_keywords:
            return 0.0
        
        answer_lower = answer.lower()
        matched_keywords = 0
        
        for keyword in expected_keywords:
            if keyword.lower() in answer_lower:
                matched_keywords += 1
        
        # Calculate score based on keyword match ratio
        keyword_score = (matched_keywords / len(expected_keywords)) * 20
        
        # Check for sample answer points
        matched_points = 0
        for point in sample_points:
            if any(word in answer_lower for word in point.lower().split()):
                matched_points += 1
        
        points_score = (matched_points / len(sample_points)) * 20 if sample_points else 0
        
        return min(keyword_score + points_score, 40)
    
    def _calculate_structure_score(self, answer: str, question_type: str) -> float:
        """Calculate structure score based on answer organization"""
        if not answer:
            return 0.0
        
        score = 0.0
        
        # Check for clear introduction
        if any(phrase in answer.lower() for phrase in ['i would', 'in my experience', 'let me explain', 'i think']):
            score += 5
        
        # Check for logical flow
        if any(phrase in answer.lower() for phrase in ['first', 'then', 'next', 'finally', 'after that']):
            score += 5
        
        # Check for conclusion
        if any(phrase in answer.lower() for phrase in ['in conclusion', 'to summarize', 'the result was', 'the outcome']):
            score += 5
        
        # Check for STAR format for behavioral questions
        if question_type == 'behavioral':
            star_elements = ['situation', 'task', 'action', 'result']
            star_count = sum(1 for element in star_elements if element in answer.lower())
            score += (star_count / len(star_elements)) * 5
        
        return min(score, 20)
    
    def _calculate_depth_score(self, answer: str, question: Dict) -> float:
        """Calculate depth and correctness score"""
        if not answer:
            return 0.0
        
        score = 0.0
        
        # Check for specific examples
        if any(phrase in answer.lower() for phrase in ['for example', 'specifically', 'in one case', 'when i']):
            score += 10
        
        # Check for technical details (for technical questions)
        if question.get('question_type') == 'technical':
            technical_indicators = ['because', 'due to', 'the reason', 'this is because', 'the advantage']
            if any(indicator in answer.lower() for indicator in technical_indicators):
                score += 10
        
        # Check for quantifiable results
        if re.search(r'\d+%|\d+x|\$?\d+[km]?|\d+\s*(?:years?|months?|days?)', answer):
            score += 10
        
        return min(score, 30)
    
    def _calculate_communication_score(self, answer: str) -> float:
        """Calculate communication and clarity score"""
        if not answer:
            return 0.0
        
        score = 10.0  # Start with full score
        
        # Check for rambling (too long without structure)
        if len(answer.split()) > 200:
            score -= 2
        
        # Check for clarity issues
        unclear_phrases = ['um', 'uh', 'like', 'you know', 'basically', 'literally']
        unclear_count = sum(answer.lower().count(phrase) for phrase in unclear_phrases)
        score -= min(unclear_count * 0.5, 3)
        
        # Check for incomplete sentences
        if answer.count('.') < len(answer.split()) / 20:  # Rough sentence count
            score -= 2
        
        return max(score, 0)
    
    def _generate_answer_feedback(self, question: Dict, answer: str, overall_score: float, scores: Dict) -> str:
        """Generate detailed feedback for the answer"""
        feedback_parts = []
        
        # Overall performance
        if overall_score >= 80:
            feedback_parts.append("Excellent answer! You provided a comprehensive response with specific examples.")
        elif overall_score >= 60:
            feedback_parts.append("Good answer with room for improvement. You covered the main points well.")
        else:
            feedback_parts.append("Your answer needs improvement. Focus on providing more specific examples and clearer structure.")
        
        # Content feedback
        if scores['content'] >= 30:
            feedback_parts.append("Great job covering the key points and using relevant examples.")
        elif scores['content'] >= 20:
            feedback_parts.append("You covered most of the important points. Try to include more specific examples.")
        else:
            feedback_parts.append("Focus on addressing the specific question and providing relevant examples.")
        
        # Structure feedback
        if scores['structure'] >= 15:
            feedback_parts.append("Your answer was well-structured and easy to follow.")
        elif scores['structure'] >= 10:
            feedback_parts.append("Your answer had good structure. Consider using more transition words.")
        else:
            feedback_parts.append("Work on organizing your answer with a clear beginning, middle, and end.")
        
        # Depth feedback
        if scores['depth'] >= 20:
            feedback_parts.append("You provided good depth and technical detail.")
        elif scores['depth'] >= 10:
            feedback_parts.append("Add more specific examples and technical details.")
        else:
            feedback_parts.append("Provide more specific examples and explain your reasoning.")
        
        return " ".join(feedback_parts)
    
    def _generate_improvement_suggestions(self, question: Dict, answer: str, overall_score: float) -> List[str]:
        """Generate specific improvement suggestions"""
        suggestions = []
        
        if overall_score < 60:
            suggestions.append("Practice using the STAR method for behavioral questions")
            suggestions.append("Include specific examples from your experience")
            suggestions.append("Structure your answers with clear introduction and conclusion")
        
        if question.get('question_type') == 'technical' and overall_score < 70:
            suggestions.append("Explain the 'why' behind your technical decisions")
            suggestions.append("Include relevant technical details and trade-offs")
        
        if len(answer.split()) < 50:
            suggestions.append("Provide more detailed explanations")
            suggestions.append("Include specific examples and outcomes")
        
        return suggestions
    
    def run(self):
        """Main Streamlit interface for mock interview generation and taking"""
        st.title("🎤 Mock Interview")
        
        # Interview source selection
        st.subheader("Select Interview Source")
        source_type = st.radio(
            "Choose how to generate your interview:",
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
        
            # Interview configuration
        if resume_struct or jd_text:
            st.subheader("Interview Configuration")
            
            col1, col2 = st.columns(2)
            with col1:
                num_questions = st.slider("Number of Questions", 5, 15, 10)
                interview_type = st.selectbox("Interview Type", ["technical", "behavioral", "mixed", "general"])
            
            with col2:
                difficulty = st.selectbox("Difficulty", ["easy", "medium", "hard", "mixed"])
                focus_areas = st.multiselect(
                    "Focus Areas (optional)",
                    ["Technical Skills", "Problem Solving", "System Design", "Behavioral", "Leadership"]
                )
            
            if st.button("Generate Interview", type="primary"):
                with st.spinner("Generating interview questions..."):
                    interview_id = generate_mock_interview(
                        resume_struct=resume_struct,
                        jd_text=jd_text,
                        num_questions=num_questions,
                        interview_type=interview_type,
                        difficulty=difficulty,
                        focus_areas=focus_areas
                    )
                
                if interview_id:
                    st.session_state['current_interview_id'] = interview_id
                    st.success(f"Interview generated successfully! Interview ID: {interview_id}")
                    st.rerun()
                else:
                    st.error("Failed to generate interview. Please try again.")
        
        # Take interview if one is available
        if 'current_interview_id' in st.session_state:
            self._display_interview_interface(st.session_state['current_interview_id'])
    
    def _display_interview_interface(self, interview_id: int):
        """Display the interview interface for taking the interview"""
        st.subheader("Take Your Interview")
        
        # Get interview data
        user_id = get_user_id()
        interview_data = self.db.get_interview(user_id, interview_id)
        
        if not interview_data:
            st.error("Interview not found")
            return
        
        questions = interview_data.get('questions', [])
        if not questions:
            st.error("No questions found in interview")
            return
        
        # Display questions and collect answers
        user_answers = []
        
        for i, question in enumerate(questions):
            st.write(f"**Q{i+1}:** {question.get('q_text', '')}")
            
            # Show hint if available
            if question.get('hint'):
                with st.expander("💡 Hint"):
                    st.write(question['hint'])
            
            # Show answering tips if available
            if question.get('answering_tips'):
                with st.expander("📝 Answering Tips"):
                    st.write(question['answering_tips'])
            
            # Answer input
            answer = st.text_area(
                f"Your answer for Q{i+1}",
                key=f"interview_q_{i}",
                height=150,
                help="Provide a detailed answer. Use the STAR method for behavioral questions."
            )
            user_answers.append(answer)
            
            st.divider()
        
        if st.button("Submit Interview", type="primary"):
            # Evaluate the interview
            with st.spinner("Evaluating your interview..."):
                results = evaluate_interview(interview_id, user_answers)
            
            if results:
                st.success(f"Interview completed! Your overall score: {results['score_overall']:.1f}%")
                
                # Display detailed results
                st.subheader("Detailed Results")
                
                for i, result in enumerate(results['question_results']):
                    with st.expander(f"Question {i+1} - Score: {result['score']:.1f}"):
                        st.write(f"**Comments:** {result['comments']}")
                        if result.get('improvement_areas'):
                            st.write(f"**Improvement Areas:** {', '.join(result['improvement_areas'])}")
                
                st.subheader("Overall Summary")
                st.write(results['summary_actionable'])
                
                # Clear interview from session
                if 'current_interview_id' in st.session_state:
                    del st.session_state['current_interview_id']

def generate_mock_interview(resume_struct=None, jd_text=None, num_questions=10, 
                          interview_type='mixed', difficulty='mixed', focus_areas=None) -> int:
    """
    Generate high-quality mock interview - callable from Streamlit
    
    Args:
        resume_struct: Parsed resume structure
        jd_text: Job description text
        num_questions: Number of questions to generate
        interview_type: Type of interview ('technical', 'behavioral', 'general', 'mixed')
        difficulty: Difficulty level ('easy', 'medium', 'hard', 'mixed')
        focus_areas: List of focus areas
        
    Returns:
        interview_id: ID of the generated interview
    """
    conductor = MockInterviewConductor()
    user_id = get_user_id()
    
    # Analyze interview context
    context = conductor.analyze_interview_context(resume_struct, jd_text, interview_type)
    # Generate questions
    questions = conductor.generate_interview_questions(context, num_questions, difficulty)
    
    if not questions:
        return None
    
    # Save interview to database
    interview_data = {
        'interview_type': interview_type,
        'questions': questions,
        'user_answers': [],
        'scores': [],
        'overall_score': 0.0,
        'feedback': '',
        'question_results': [],
        'summary_actionable': '',
        'context': context
    }
    
    interview_id = conductor.db.save_interview(user_id, interview_data)
    return interview_id

def evaluate_interview(interview_id: int, answers_transcripts: List[str]) -> Dict:
    """
    Evaluate interview answers with comprehensive scoring - callable from Streamlit
    
    Args:
        interview_id: ID of the interview to evaluate
        answers_transcripts: List of answer texts
        
    Returns:
        Dict with evaluation results
    """
    conductor = MockInterviewConductor()
    user_id = get_user_id()
    
    # Get interview from database
    interview_data = conductor.db.get_interview(user_id, interview_id)
    if not interview_data:
        return {"error": "Interview not found"}
    
    questions = interview_data['questions']
    
    # Evaluate each answer
    question_results = []
    total_score = 0
    
    for i, question in enumerate(questions):
        answer = answers_transcripts[i] if i < len(answers_transcripts) else ''
        
        # Evaluate the answer
        evaluation = conductor.evaluate_interview_answer(question, answer)
        
        question_results.append({
            'q_id': question.get('q_id', i+1),
            'score': evaluation['score'],
            'comments': evaluation['feedback'],
            'improvement_areas': evaluation['improvement_suggestions']
        })
        
        total_score += evaluation['score']
    
    # Calculate overall score
    overall_score = total_score / len(questions) if questions else 0
    
    # Generate summary
    summary_actionable = conductor._generate_interview_summary(question_results, overall_score)
    
    return {
        'score_overall': overall_score,
        'question_results': question_results,
        'summary_actionable': summary_actionable
    }

def transcribe_audio(audio_blob) -> str:
    """
    Transcribe audio to text - callable from Streamlit
    
    Args:
        audio_blob: Audio data blob
        
    Returns:
        Transcribed text
    """
    conductor = MockInterviewConductor()
    return conductor.transcribe_audio(audio_blob)


def main():
    """Main function for standalone execution"""
    st.title("🎤 Enhanced Mock Interview")
    st.write("This module has been completely rewritten with comprehensive evaluation and voice support.")
    
    # Show sample interview question
    st.subheader("Sample Interview Question")
    st.write("**Question:** Tell me about a challenging project you worked on and how you overcame the obstacles.")
    st.write("**Hint:** Use the STAR method: Situation, Task, Action, Result")
    st.write("**Sample Answer Points:**")
    st.write("• Describe the specific situation and challenges")
    st.write("• Explain your role and responsibilities")
    st.write("• Detail the actions you took")
    st.write("• Highlight the positive results and learnings")

if __name__ == "__main__":
    main()