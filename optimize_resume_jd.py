"""
Resume Optimization Module - Optimize resume according to job description
"""
import streamlit as st
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from database import CareerPlatformDB
from utils import get_user_id, calculate_ats_score, display_score, extract_text_from_file, parse_resume, get_embeddings, calculate_similarity
from config import OPENAI_API_KEY, OPENAI_MODEL, RESUME_SCORE_WEIGHTS, ALLOWED_EXTENSIONS, MAX_FILE_SIZE
import os
import re
from typing import Dict
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ResumeOptimizer:
    """Handle resume optimization according to job description"""
    
    def __init__(self):
        self.db = CareerPlatformDB()
        self.llm = ChatOpenAI(
            openai_api_key=OPENAI_API_KEY,
            model_name=OPENAI_MODEL,
            temperature=0.7
        )
    
    def job_description_form(self):
        """Display job description input form"""
        st.subheader("📋 Job Description Input")
        
        # Option 1: Upload JD file
        st.write("**Option 1: Upload Job Description File**")
        jd_file = st.file_uploader(
            "Upload Job Description",
            type=['pdf', 'docx', 'doc', 'txt'],
            help="Supported formats: PDF, DOCX, DOC, TXT (Max 10MB)",
            key="jd_upload"
        )
        
        jd_text = ""
        if jd_file:
            if jd_file.size > MAX_FILE_SIZE:
                st.error(f"File size too large. Maximum size allowed: {MAX_FILE_SIZE / (1024*1024):.1f}MB")
                return None, None
            
            try:
                jd_text = extract_text_from_file(jd_file)
                if not jd_text.strip():
                    st.error("Could not extract text from the uploaded file.")
                    return None, None
                
                st.success("✅ Job description uploaded successfully!")
                
            except Exception as e:
                st.error(f"Error processing file: {str(e)}")
                return None, None
        
        # Option 2: Manual input
        st.write("**Option 2: Enter Job Description Manually**")
        manual_jd = st.text_area(
            "Job Description",
            value=jd_text,
            height=200,
            placeholder="Enter the complete job description here..."
        )
        
        if manual_jd:
            jd_text = manual_jd
        
        # Extract job details
        if jd_text:
            job_details = self._extract_job_details(jd_text)
            return jd_text, job_details
        
        return None, None
    
    def _extract_job_details(self, jd_text):
        """Extract key details from job description"""
        job_details = {}
        
        # Extract job title
        title_patterns = [
            r'(?:position|role|title)[:\s]*([A-Za-z\s]+)',
            r'([A-Za-z\s]+)\s+(?:engineer|developer|manager|analyst|specialist)',
            r'we are looking for\s+([A-Za-z\s]+)',
        ]
        
        for pattern in title_patterns:
            match = re.search(pattern, jd_text, re.IGNORECASE)
            if match:
                job_details['title'] = match.group(1).strip()
                break
        
        # Extract company name
        company_patterns = [
            r'at\s+([A-Za-z\s&.,]+)',
            r'([A-Za-z\s&.,]+)\s+is hiring',
            r'company[:\s]*([A-Za-z\s&.,]+)',
        ]
        
        for pattern in company_patterns:
            match = re.search(pattern, jd_text, re.IGNORECASE)
            if match:
                job_details['company'] = match.group(1).strip()
                break
        
        # Extract requirements
        requirements_patterns = [
            r'requirements?[:\s]*\n?(.*?)(?=\n\s*(?:responsibilities|benefits|qualifications|\n\n|\Z))',
            r'qualifications?[:\s]*\n?(.*?)(?=\n\s*(?:responsibilities|benefits|requirements|\n\n|\Z))',
            r'must have[:\s]*\n?(.*?)(?=\n\s*(?:nice to have|preferred|benefits|\n\n|\Z))',
        ]
        
        for pattern in requirements_patterns:
            match = re.search(pattern, jd_text, re.DOTALL | re.IGNORECASE)
            if match:
                job_details['requirements'] = match.group(1).strip()
                break
        
        # Extract responsibilities
        responsibilities_patterns = [
            r'responsibilities?[:\s]*\n?(.*?)(?=\n\s*(?:requirements|qualifications|benefits|\n\n|\Z))',
            r'what you\'ll do[:\s]*\n?(.*?)(?=\n\s*(?:requirements|qualifications|benefits|\n\n|\Z))',
            r'key responsibilities?[:\s]*\n?(.*?)(?=\n\s*(?:requirements|qualifications|benefits|\n\n|\Z))',
        ]
        
        for pattern in responsibilities_patterns:
            match = re.search(pattern, jd_text, re.DOTALL | re.IGNORECASE)
            if match:
                job_details['responsibilities'] = match.group(1).strip()
                break
        
        return job_details
    
    def resume_upload_form(self):
        """Display resume upload form"""
        st.subheader("📄 Upload Your Resume")
        
        # Option 1: Upload resume file
        uploaded_file = st.file_uploader(
            "Upload your resume",
            type=['pdf', 'docx', 'doc', 'txt'],
            help="Supported formats: PDF, DOCX, DOC, TXT (Max 10MB)",
            key="resume_upload"
        )
        
        if uploaded_file:
            if uploaded_file.size > MAX_FILE_SIZE:
                st.error(f"File size too large. Maximum size allowed: {MAX_FILE_SIZE / (1024*1024):.1f}MB")
                return None
            
            try:
                resume_text = extract_text_from_file(uploaded_file)
                if not resume_text.strip():
                    st.error("Could not extract text from the uploaded file.")
                    return None
                
                st.success("✅ Resume uploaded successfully!")
                return resume_text
                
            except Exception as e:
                st.error(f"Error processing file: {str(e)}")
                return None
        
        # Option 2: Use existing resume from database
        st.write("**Option 2: Use Existing Resume**")
        user_id = get_user_id()
        existing_resumes = self.db.get_user_resumes(user_id)
        
        if existing_resumes:
            resume_options = {f"{r['name']} (Score: {r['ats_score']:.1f})": r['id'] for r in existing_resumes}
            selected_resume = st.selectbox("Select existing resume", list(resume_options.keys()))
            
            if selected_resume:
                resume_id = resume_options[selected_resume]
                resume_data = self.db.get_resume(user_id, resume_id)
                
                if resume_data:
                    # Reconstruct resume text from database
                    resume_text = self._reconstruct_resume_text(resume_data)
                    return resume_text
        
        return None
    
    def _reconstruct_resume_text(self, resume_data):
        """Reconstruct resume text from database data"""
        resume_text = f"""
{resume_data.get('name', '')}
{resume_data.get('email', '')} | {resume_data.get('phone', '')} | {resume_data.get('location', '')}
{resume_data.get('linkedin', '')}

PROFESSIONAL SUMMARY
{resume_data.get('summary', '')}

EDUCATION
{resume_data.get('education', '')}

EXPERIENCE
{resume_data.get('experience', '')}

SKILLS
{resume_data.get('skills', '')}

PROJECTS
{resume_data.get('projects', '')}

CERTIFICATIONS
{resume_data.get('certifications', '')}

ACHIEVEMENTS
{resume_data.get('achievements', '')}
"""
        return resume_text.strip()
    
    def optimization_form(self, resume_text, jd_text, job_details):
        """Display optimization options form"""
        st.subheader("🎯 Optimization Options")
        
        with st.form("optimization_form"):
            # Display extracted job details
            if job_details:
                st.write("**Extracted Job Details:**")
                if job_details.get('title'):
                    st.write(f"**Job Title:** {job_details['title']}")
                if job_details.get('company'):
                    st.write(f"**Company:** {job_details['company']}")
                if job_details.get('requirements'):
                    st.write(f"**Requirements:** {job_details['requirements'][:200]}...")
            
            # Optimization options
            st.write("**Choose optimization options:**")
            
            col1, col2 = st.columns(2)
            
            with col1:
                optimize_keywords = st.checkbox("Optimize Keywords", value=True, 
                                              help="Match resume keywords with job description")
                optimize_format = st.checkbox("Optimize Formatting", value=True,
                                            help="Improve resume structure and formatting")
                add_quantifiable = st.checkbox("Add Quantifiable Achievements", value=True,
                                             help="Suggest ways to add numbers and metrics")
            
            with col2:
                optimize_summary = st.checkbox("Optimize Summary", value=True,
                                             help="Tailor professional summary to job")
                optimize_skills = st.checkbox("Optimize Skills Section", value=True,
                                            help="Reorder and highlight relevant skills")
                add_missing_skills = st.checkbox("Suggest Missing Skills", value=True,
                                               help="Identify skills from JD not in resume")
            
            # Additional customization
            st.write("**Additional Customization:**")
            custom_instructions = st.text_area(
                "Custom Instructions (Optional)",
                placeholder="Any specific changes you'd like to make to your resume...",
                height=100
            )
            
            submitted = st.form_submit_button("🚀 Optimize Resume", type="primary")
            
            if submitted:
                optimization_options = {
                    'optimize_keywords': optimize_keywords,
                    'optimize_format': optimize_format,
                    'add_quantifiable': add_quantifiable,
                    'optimize_summary': optimize_summary,
                    'optimize_skills': optimize_skills,
                    'add_missing_skills': add_missing_skills,
                    'custom_instructions': custom_instructions
                }
                
                return optimization_options
        
        return None
    
    def optimize_resume_with_llm(self, resume_text, jd_text, job_details, optimization_options):
        """Optimize resume using LLM based on job description"""
        st.info("🤖 Optimizing your resume for the job description...")
        
        # Create optimization prompt
        optimization_prompt = PromptTemplate(
            input_variables=["resume_text", "jd_text", "job_title", "company", "requirements", 
                           "responsibilities", "optimize_keywords", "optimize_format", 
                           "add_quantifiable", "optimize_summary", "optimize_skills", 
                           "add_missing_skills", "custom_instructions"],
            template="""
            Optimize the following resume to match the job description and requirements:
            
            JOB DESCRIPTION:
            {jd_text}
            
            JOB DETAILS:
            Title: {job_title}
            Company: {company}
            Requirements: {requirements}
            Responsibilities: {responsibilities}
            
            CURRENT RESUME:
            {resume_text}
            
            OPTIMIZATION OPTIONS:
            - Optimize Keywords: {optimize_keywords}
            - Optimize Formatting: {optimize_format}
            - Add Quantifiable Achievements: {add_quantifiable}
            - Optimize Summary: {optimize_summary}
            - Optimize Skills Section: {optimize_skills}
            - Add Missing Skills: {add_missing_skills}
            - Custom Instructions: {custom_instructions}
            
            Please create an optimized resume that:
            1. Incorporates relevant keywords from the job description
            2. Highlights skills and experiences that match the job requirements
            3. Uses action verbs and quantifiable achievements where possible
            4. Maintains professional formatting and structure
            5. Tailors the content to the specific role and company
            6. Follows ATS best practices
            7. Incorporates any custom instructions provided
            
            Format the output as a clean, professional, ATS-optimized resume.
            """
        )
        
        try:
            # Generate optimized resume using new LangChain syntax
            prompt_text = optimization_prompt.format(
                resume_text=resume_text,
                jd_text=jd_text,
                job_title=job_details.get('title', ''),
                company=job_details.get('company', ''),
                requirements=job_details.get('requirements', ''),
                responsibilities=job_details.get('responsibilities', ''),
                optimize_keywords=optimization_options['optimize_keywords'],
                optimize_format=optimization_options['optimize_format'],
                add_quantifiable=optimization_options['add_quantifiable'],
                optimize_summary=optimization_options['optimize_summary'],
                optimize_skills=optimization_options['optimize_skills'],
                add_missing_skills=optimization_options['add_missing_skills'],
                custom_instructions=optimization_options['custom_instructions']
            )
            
            # Generate optimized resume
            response = self.llm.invoke(prompt_text)
            if hasattr(response, 'content'):
                optimized_resume = response.content
            elif hasattr(response, 'text'):
                optimized_resume = response.text
            else:
                optimized_resume = str(response)
            
            return optimized_resume
            
        except Exception as e:
            st.error(f"Error optimizing resume: {str(e)}")
            return None
    
    def score_resume_against_jd(self, resume_struct, jd_text):
        """
        Score resume against job description using embeddings and keyword matching
        
        Returns:
            Dict with keys: score, matched_keywords, missing_keywords, recommendation
        """
        # Get embeddings for resume and JD
        resume_text = self._resume_struct_to_text(resume_struct)
        resume_embedding = get_embeddings(resume_text)
        jd_embedding = get_embeddings(jd_text)
        
        # Calculate semantic similarity (60% weight)
        semantic_similarity = calculate_similarity(resume_embedding, jd_embedding)
        semantic_score = semantic_similarity * 100
        
        # Calculate keyword coverage (40% weight)
        keyword_analysis = self._analyze_keyword_coverage(resume_text, jd_text)
        keyword_score = keyword_analysis['coverage_percentage']
        
        # Calculate weighted score
        total_score = (semantic_score * 0.6) + (keyword_score * 0.4)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(resume_struct, jd_text, keyword_analysis)
        
        return {
            'score': total_score,
            'matched_keywords': keyword_analysis['matched_keywords'],
            'missing_keywords': keyword_analysis['missing_keywords'],
            'recommendation': recommendations,
            'semantic_score': semantic_score,
            'keyword_score': keyword_score
        }
    
    def calculate_optimization_score(self, original_resume, optimized_resume, jd_text):
        """Calculate optimization score with enhanced analysis"""
        # Parse resumes to get structured data
        original_struct = parse_resume(resume_text=original_resume)
        optimized_struct = parse_resume(resume_text=optimized_resume)
        
        # Calculate ATS scores
        original_ats_result = calculate_ats_score(original_struct, jd_text)
        optimized_ats_result = calculate_ats_score(optimized_struct, jd_text)
        
        original_ats = original_ats_result.get('score', 0.0)
        optimized_ats = optimized_ats_result.get('score', 0.0)
        
        # Calculate JD matching scores
        original_jd_score = self.score_resume_against_jd(original_struct, jd_text)
        optimized_jd_score = self.score_resume_against_jd(optimized_struct, jd_text)
        
        # Calculate improvement score
        improvement_score = optimized_ats - original_ats
        jd_improvement = optimized_jd_score['score'] - original_jd_score['score']
        
        # Calculate overall optimization score
        optimization_score = (optimized_ats * 0.3) + (optimized_jd_score['score'] * 0.7)
        
        return {
            'optimization_score': optimization_score,
            'original_ats': original_ats,
            'optimized_ats': optimized_ats,
            'original_jd_score': original_jd_score['score'],
            'optimized_jd_score': optimized_jd_score['score'],
            'keyword_match': optimized_jd_score['keyword_score'],
            'semantic_match': optimized_jd_score['semantic_score'],
            'improvement': improvement_score,
            'jd_improvement': jd_improvement,
            'matched_keywords': optimized_jd_score['matched_keywords'],
            'missing_keywords': optimized_jd_score['missing_keywords'],
            'recommendations': optimized_jd_score['recommendation']
        }
    
    def _resume_struct_to_text(self, resume_struct):
        """Convert resume structure to text for embedding"""
        text_parts = []
        
        if resume_struct.get('summary'):
            text_parts.append(resume_struct['summary'])
        
        if resume_struct.get('experiences'):
            for exp in resume_struct['experiences']:
                text_parts.append(f"{exp.get('title', '')} {exp.get('company', '')}")
                text_parts.extend(exp.get('bullets', []))
        
        if resume_struct.get('skills'):
            text_parts.extend(resume_struct['skills'])
        
        if resume_struct.get('projects'):
            for proj in resume_struct['projects']:
                text_parts.append(f"{proj.get('name', '')} {proj.get('description', '')}")
        
        return ' '.join(text_parts)
    
    def _analyze_keyword_coverage(self, resume_text, jd_text):
        """Analyze keyword coverage between resume and job description"""
        # Extract important keywords from JD (filter out common words)
        common_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'must', 'shall'}
        
        jd_words = set(re.findall(r'\b[A-Za-z]{3,}\b', jd_text.lower()))
        jd_keywords = jd_words - common_words
        
        resume_words = set(re.findall(r'\b[A-Za-z]{3,}\b', resume_text.lower()))
        resume_keywords = resume_words - common_words
        
        # Find matched and missing keywords
        matched_keywords = list(jd_keywords.intersection(resume_keywords))
        missing_keywords = list(jd_keywords - resume_keywords)
        
        # Calculate coverage percentage
        coverage_percentage = (len(matched_keywords) / len(jd_keywords)) * 100 if jd_keywords else 0
        
        return {
            'matched_keywords': matched_keywords,
            'missing_keywords': missing_keywords,
            'coverage_percentage': min(coverage_percentage, 100)
        }
    
    def _generate_recommendations(self, resume_struct, jd_text, keyword_analysis):
        """Generate recommendations for improving resume"""
        recommendations = []
        
        # Check for missing important keywords
        if keyword_analysis['missing_keywords']:
            top_missing = keyword_analysis['missing_keywords'][:5]  # Top 5 missing
            recommendations.append(f"Consider adding these keywords: {', '.join(top_missing)}")
        
        # Check for weak sections
        if not resume_struct.get('summary'):
            recommendations.append("Add a professional summary that highlights your key qualifications")
        
        if not resume_struct.get('experiences'):
            recommendations.append("Include detailed work experience with quantifiable achievements")
        
        if not resume_struct.get('skills'):
            recommendations.append("Add a comprehensive skills section")
        
        # Check for quantifiable achievements
        resume_text = self._resume_struct_to_text(resume_struct)
        if not re.search(r'\d+%|\d+x|\$\d+|\d+\s*(years?|months?|days?)', resume_text):
            recommendations.append("Add quantifiable achievements with numbers and metrics")
        
        return recommendations
    
    def save_optimized_resume(self, user_id, resume_text, jd_text, job_details, optimized_resume, scores):
        """Save optimized resume and job description to database with enhanced data"""
        # Parse job description and get embeddings
        jd_keywords = self._extract_jd_keywords(jd_text)
        jd_embeddings = get_embeddings(jd_text)
        jd_embeddings_id = f"jd_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Save job description with enhanced data
        jd_data = {
            'title': job_details.get('title', ''),
            'company': job_details.get('company', ''),
            'description': jd_text,
            'requirements': job_details.get('requirements', ''),
            'parsed_keywords': jd_keywords,
            'embeddings_id': jd_embeddings_id
        }
        jd_id = self.db.save_job_description(user_id, jd_data)
        
        # Parse optimized resume to get structured data
        parsed_struct = parse_resume(resume_text=optimized_resume)
        
        # Get embeddings for optimized resume
        resume_embeddings = get_embeddings(optimized_resume)
        resume_embeddings_id = f"resume_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Prepare resume data for database
        resume_data = {
            'name': parsed_struct.get('name', ''),
            'email': parsed_struct.get('contact', {}).get('email', ''),
            'phone': parsed_struct.get('contact', {}).get('phone', ''),
            'summary': parsed_struct.get('summary', ''),
            'education': '\n'.join([f"{edu.get('degree', '')} - {edu.get('institution', '')}" for edu in parsed_struct.get('education', [])]),
            'experience': '\n'.join([f"{exp.get('title', '')} - {exp.get('company', '')}" for exp in parsed_struct.get('experiences', [])]),
            'skills': ', '.join(parsed_struct.get('skills', [])),
            'projects': '\n'.join([f"{proj.get('name', '')}: {proj.get('description', '')}" for proj in parsed_struct.get('projects', [])]),
            'certifications': '\n'.join(parsed_struct.get('certifications', [])),
            'template': 'professional',
            'ats_score': scores['optimization_score'],
            'parsed_struct': parsed_struct,
            'embeddings_id': resume_embeddings_id
        }
        
        # Save optimized resume
        resume_id = self.db.save_resume(user_id, resume_data)
        
        # Return enhanced payload
        return {
            'resume_id': resume_id,
            'jd_id': jd_id,
            'parsed_resume_struct': parsed_struct,
            'embeddings_id': resume_embeddings_id,
            'ats_score': scores['optimization_score'],
            'optimized_resume': optimized_resume,
            'scores': scores
        }
    
    def _extract_jd_keywords(self, jd_text):
        """Extract important keywords from job description"""
        # Extract technical terms, skills, and important nouns
        technical_patterns = [
            r'\b[A-Z][a-z]*(?:Script|Scripting|Scripts|Scripted)\b',  # JavaScript, Python, etc.
            r'\b[A-Z][a-z]*(?:SQL|DB|Database|Data)\b',  # Database terms
            r'\b[A-Z][a-z]*(?:Cloud|AWS|Azure|GCP)\b',  # Cloud terms
            r'\b[A-Z][a-z]*(?:ML|AI|Machine|Learning|Analytics)\b',  # AI/ML terms
            r'\b[A-Z][a-z]*(?:DevOps|CI/CD|Docker|Kubernetes)\b',  # DevOps terms
        ]
        
        keywords = set()
        for pattern in technical_patterns:
            matches = re.findall(pattern, jd_text, re.IGNORECASE)
            keywords.update(matches)
        
        # Extract other important terms (3+ characters, not common words)
        common_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'must', 'shall', 'this', 'that', 'these', 'those', 'a', 'an', 'as', 'are', 'was', 'were', 'said', 'each', 'which', 'their', 'time', 'will', 'about', 'if', 'up', 'out', 'many', 'then', 'them', 'can', 'only', 'other', 'new', 'some', 'what', 'time', 'very', 'when', 'much', 'get', 'through', 'back', 'much', 'go', 'good', 'make', 'year', 'work', 'first', 'well', 'way', 'even', 'new', 'want', 'because', 'any', 'these', 'give', 'day', 'most', 'us'}
        
        words = re.findall(r'\b[A-Za-z]{3,}\b', jd_text.lower())
        important_words = [word for word in words if word not in common_words]
        keywords.update(important_words[:20])  # Top 20 important words
        
        return list(keywords)
    
    def display_optimization_results(self, original_resume, optimized_resume, scores):
        """Display optimization results"""
        st.success("✅ Resume optimized successfully!")
        
        # Display optimization scores
        st.subheader("📊 Optimization Analysis")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Optimization Score", f"{scores['optimization_score']:.1f}/100")
        
        with col2:
            st.metric("Original ATS Score", f"{scores['original_ats']:.1f}/100")
        
        with col3:
            st.metric("Optimized ATS Score", f"{scores['optimized_ats']:.1f}/100")
        
        with col4:
            improvement = scores['improvement']
            st.metric("Improvement", f"{improvement:+.1f}", delta=f"{improvement:+.1f}")
        
        # Display detailed analysis
        st.subheader("📈 Detailed Analysis")
        st.write(f"**Optimization Score:** {display_score(scores['optimization_score'])}")
        st.write(f"**Keyword Match:** {display_score(scores['keyword_match'])}")
        st.write(f"**ATS Improvement:** {scores['improvement']:+.1f} points")
        
        # Display optimized resume
        st.subheader("📄 Your Optimized Resume")
        st.text_area("Optimized Resume", optimized_resume, height=600)
        
        # Download option
        st.download_button(
            label="📥 Download Optimized Resume",
            data=optimized_resume,
            file_name="optimized_resume.txt",
            mime="text/plain"
        )
    
    def run(self):
        """Main function to run resume optimization"""
        st.title("🎯 Optimize Resume for Job Description")
        
        # Get user ID
        user_id = get_user_id()
        
        # Job description input
        jd_text, job_details = self.job_description_form()
        
        if jd_text and job_details:
            # Resume upload
            resume_text = self.resume_upload_form()
            
            if resume_text:
                # Optimization options
                optimization_options = self.optimization_form(resume_text, jd_text, job_details)
                
                if optimization_options:
                    # Optimize resume with LLM
                    optimized_resume = self.optimize_resume_with_llm(
                        resume_text, jd_text, job_details, optimization_options
                    )
                    
                    if optimized_resume:
                        # Calculate optimization scores
                        scores = self.calculate_optimization_score(resume_text, optimized_resume, jd_text)
                        
                        # Save to database
                        result = self.save_optimized_resume(
                            user_id, resume_text, jd_text, job_details, optimized_resume, scores
                        )
                        resume_id = result['resume_id']
                        jd_id = result['jd_id']
                        
                        # Display results
                        self.display_optimization_results(resume_text, optimized_resume, scores)
                        
                        # Offer next steps
                        st.subheader("🎯 Next Steps")
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            if st.button("📝 Take Mock Test", type="secondary"):
                                st.session_state['next_action'] = 'mock_test'
                                st.rerun()
                        
                        with col2:
                            if st.button("🎤 Take Mock Interview", type="secondary"):
                                st.session_state['next_action'] = 'mock_interview'
                                st.rerun()
                        
                        # Store data in session for next steps
                        st.session_state['current_resume'] = optimized_resume
                        st.session_state['current_resume_id'] = resume_id
                        st.session_state['current_jd'] = jd_text

def optimize_resume_for_jd(resume_text: str, jd_text: str, optimization_options: Dict) -> Dict:
    """
    Optimize resume for job description - callable from Streamlit
    
    Args:
        resume_text: Original resume text
        jd_text: Job description text
        optimization_options: Dictionary containing optimization preferences
        
    Returns:
        Dict with keys: resume_id, jd_id, parsed_resume_struct, embeddings_id, ats_score, optimized_resume, scores
    """
    optimizer = ResumeOptimizer()
    user_id = get_user_id()
    
    # Extract job details
    job_details = optimizer._extract_job_details(jd_text)
    
    # Optimize resume with LLM
    optimized_resume = optimizer.optimize_resume_with_llm(resume_text, jd_text, job_details, optimization_options)
    
    if not optimized_resume:
        return {"error": "Failed to optimize resume"}
    
    # Calculate optimization scores
    scores = optimizer.calculate_optimization_score(resume_text, optimized_resume, jd_text)
    
    # Save to database and return enhanced payload
    return optimizer.save_optimized_resume(user_id, resume_text, jd_text, job_details, optimized_resume, scores)

def main():
    """Main function for standalone execution"""
    optimizer = ResumeOptimizer()
    optimizer.run()

if __name__ == "__main__":
    main()
