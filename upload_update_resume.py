"""
Resume Upload & Update Module - Upload existing resume and update it
"""
import streamlit as st
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from database import CareerPlatformDB
from utils import get_user_id, calculate_ats_score, format_resume_for_display, display_score, extract_text_from_file, parse_resume, get_embeddings
from config import OPENAI_API_KEY, OPENAI_MODEL, RESUME_SCORE_WEIGHTS, ALLOWED_EXTENSIONS, MAX_FILE_SIZE
import os
import re
from typing import Dict
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ResumeUpdater:
    """Handle resume upload and update functionality"""
    
    def __init__(self):
        self.db = CareerPlatformDB()
        self.llm = ChatOpenAI(
            openai_api_key=OPENAI_API_KEY,
            model_name=OPENAI_MODEL,
            temperature=0.7
        )
    
    def upload_resume_form(self):
        """Display resume upload form with AI analysis"""
        st.subheader("📤 Upload & Update Resume")
        
        # File upload
        uploaded_file = st.file_uploader(
            "Upload your resume",
            type=['pdf', 'docx', 'doc', 'txt'],
            help="Supported formats: PDF, DOCX, DOC, TXT (Max 10MB)"
        )
        
        if uploaded_file:
            # Check file size
            if uploaded_file.size > MAX_FILE_SIZE:
                st.error(f"File size too large. Maximum size allowed: {MAX_FILE_SIZE / (1024*1024):.1f}MB")
                return None, None
            
            # Extract text from file
            try:
                resume_text = extract_text_from_file(uploaded_file)
                if not resume_text.strip():
                    st.error("Could not extract text from the uploaded file. Please try a different file.")
                    return None, None
                
                st.success("✅ Resume uploaded successfully!")
                
                # AI Analysis instead of regex parsing
                analysis = self.analyze_resume_completeness(resume_text)
                
                # Display AI analysis results
                st.subheader("🤖 AI Resume Analysis")
                
                # Show what's present
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**✅ What's Present:**")
                    for item in analysis.get('present', []):
                        st.write(f"✓ {item}")
                    
                with col2:
                    st.markdown("**❌ What's Missing:**")
                    for item in analysis.get('missing', []):
                        st.write(f"• {item}")
                
                # Show suggestions
                if analysis.get('suggestions'):
                    st.markdown("**💡 AI Suggestions:**")
                    for suggestion in analysis['suggestions']:
                        st.write(f"• {suggestion}")
                
                # Display extracted text
                with st.expander("📄 View Original Resume Text"):
                    st.text_area("Resume Text", resume_text, height=300)
                
                return resume_text, analysis
                
            except Exception as e:
                st.error(f"Error processing file: {str(e)}")
                return None, None
        
        return None, None
    
    def analyze_resume_completeness(self, resume_text):
        """AI analyzes what's present and what's missing in the resume"""
        st.info("🤖 Analyzing your resume with AI...")
        
        analysis_prompt = PromptTemplate(
            input_variables=["resume_text"],
            template="""
            Analyze this resume and provide a structured assessment:
            
            Resume Text:
            {resume_text}
            
            Please analyze and return a JSON response with the following structure:
            {{
                "present": ["list of what's clearly present in the resume"],
                "missing": ["list of what's missing or could be improved"],
                "suggestions": ["specific actionable suggestions for improvement"],
                "overall_quality": "assessment of overall quality (poor/fair/good/excellent)",
                "ats_readiness": "assessment of ATS compatibility (poor/fair/good/excellent)",
                "current_status": {{
                    "graduation_status": "current graduation status mentioned",
                    "experience_level": "experience level indicated",
                    "skill_level": "skill proficiency levels mentioned",
                    "achievement_style": "how achievements are presented"
                }}
            }}
            
            Focus on:
            - Contact information completeness
            - Professional summary quality
            - Work experience detail and quantification
            - Skills relevance and specificity
            - Education information
            - Projects, certifications, achievements
            - Overall structure and formatting
            - ATS optimization factors
            - Current status indicators (graduation, experience level, etc.)
            
            Be specific and actionable in your suggestions.
            """
        )
        
        try:
            prompt_text = analysis_prompt.format(resume_text=resume_text)
            response = self.llm.invoke(prompt_text)
            
            if hasattr(response, 'content'):
                response_text = response.content
            elif hasattr(response, 'text'):
                response_text = response.text
            else:
                response_text = str(response)
            
            # Try to parse JSON response
            import json
            try:
                # Extract JSON from response if it's wrapped in markdown
                if '```json' in response_text:
                    json_start = response_text.find('```json') + 7
                    json_end = response_text.find('```', json_start)
                    json_text = response_text[json_start:json_end].strip()
                elif '{' in response_text and '}' in response_text:
                    json_start = response_text.find('{')
                    json_end = response_text.rfind('}') + 1
                    json_text = response_text[json_start:json_end]
                else:
                    json_text = response_text
                
                analysis = json.loads(json_text)
                return analysis
                
            except json.JSONDecodeError:
                # Fallback if JSON parsing fails
                return {
                    "present": ["Resume text extracted successfully"],
                    "missing": ["Unable to parse detailed analysis"],
                    "suggestions": ["Please review your resume manually"],
                    "overall_quality": "unknown",
                    "ats_readiness": "unknown",
                    "current_status": {
                        "graduation_status": "unknown",
                        "experience_level": "unknown",
                        "skill_level": "unknown",
                        "achievement_style": "unknown"
                    }
                }
                
        except Exception as e:
            st.error(f"Error analyzing resume: {str(e)}")
            return {
                "present": ["Resume uploaded successfully"],
                "missing": ["Analysis failed - please proceed manually"],
                "suggestions": ["Review your resume and add any missing information"],
                "overall_quality": "unknown",
                "ats_readiness": "unknown",
                "current_status": {
                    "graduation_status": "unknown",
                    "experience_level": "unknown",
                    "skill_level": "unknown",
                    "achievement_style": "unknown"
                }
            }
    
    def create_integration_plan(self, original_resume, additional_info, analysis, style_preference):
        """Phase 1: Create intelligent integration plan"""
        st.info("🧠 Creating intelligent integration plan...")
        
        integration_prompt = PromptTemplate(
            input_variables=["original_resume", "additional_info", "analysis", "style_preference"],
            template="""
            Create an intelligent integration plan for enhancing this resume.
            
            ORIGINAL RESUME:
            {original_resume}
            
            ADDITIONAL INFORMATION PROVIDED:
            {additional_info}
            
            CURRENT ANALYSIS:
            Present: {analysis_present}
            Missing: {analysis_missing}
            Current Status: {current_status}
            Quality: {quality}
            
            STYLE PREFERENCE: {style_preference}
            
            Create a detailed integration plan that specifies:
            1. What needs to be UPDATED (not just added) in the original resume
            2. How to intelligently integrate the additional information
            3. What style changes to apply based on user preference
            4. Specific sections that need enhancement
            
            Return a JSON response with this structure:
            {{
                "updates_needed": [
                    {{
                        "section": "section name",
                        "current_text": "current text to update",
                        "new_text": "updated text",
                        "reason": "why this update is needed"
                    }}
                ],
                "integrations": [
                    {{
                        "section": "section name",
                        "integration_method": "how to integrate",
                        "additional_content": "content to integrate",
                        "placement": "where to place it"
                    }}
                ],
                "style_changes": [
                    {{
                        "element": "element to change",
                        "current_style": "current style",
                        "new_style": "new style based on preference",
                        "reason": "why this change improves the resume"
                    }}
                ],
                "enhancement_strategy": "overall strategy for making this resume perfect",
                "priority_updates": ["list of most important updates to make first"]
            }}
            
            Focus on intelligent integration, not just appending. For example:
            - If user says "I'm graduated", update "Final Year Student" to "Recent Graduate"
            - If user adds skills, integrate them into existing skills section intelligently
            - Apply style preferences throughout the resume
            """
        )
        
        try:
            # Prepare analysis data
            analysis_present = ', '.join(analysis.get('present', [])) if analysis.get('present') else 'Not analyzed'
            analysis_missing = ', '.join(analysis.get('missing', [])) if analysis.get('missing') else 'Not analyzed'
            current_status = analysis.get('current_status', {})
            quality = analysis.get('overall_quality', 'Unknown')
            
            prompt_text = integration_prompt.format(
                original_resume=original_resume,
                additional_info=additional_info,
                analysis_present=analysis_present,
                analysis_missing=analysis_missing,
                current_status=str(current_status),
                quality=quality,
                style_preference=style_preference
            )
            
            response = self.llm.invoke(prompt_text)
            
            if hasattr(response, 'content'):
                response_text = response.content
            elif hasattr(response, 'text'):
                response_text = response.text
            else:
                response_text = str(response)
            
            # Parse JSON response
            import json
            try:
                if '```json' in response_text:
                    json_start = response_text.find('```json') + 7
                    json_end = response_text.find('```', json_start)
                    json_text = response_text[json_start:json_end].strip()
                elif '{' in response_text and '}' in response_text:
                    json_start = response_text.find('{')
                    json_end = response_text.rfind('}') + 1
                    json_text = response_text[json_start:json_end]
                else:
                    json_text = response_text
                
                integration_plan = json.loads(json_text)
                return integration_plan
                
            except json.JSONDecodeError:
                # Fallback plan
                return {
                    "updates_needed": [],
                    "integrations": [],
                    "style_changes": [],
                    "enhancement_strategy": "Integrate additional information and apply style preferences",
                    "priority_updates": ["Update graduation status", "Enhance skills section", "Improve professional summary"]
                }
                
        except Exception as e:
            st.error(f"Error creating integration plan: {str(e)}")
            return {
                "updates_needed": [],
                "integrations": [],
                "style_changes": [],
                "enhancement_strategy": "Basic integration of additional information",
                "priority_updates": ["Integrate additional information"]
            }
    
    def update_resume_form(self, original_text, analysis=None):
        """Display simplified form for adding additional information"""
        st.subheader("✏️ Enhance Your Resume")
        
        # Show analysis summary
        if analysis:
            st.info(f"**Current Quality:** {analysis.get('overall_quality', 'Unknown').title()} | **ATS Readiness:** {analysis.get('ats_readiness', 'Unknown').title()}")
            
            # Show what's missing
            if analysis.get('missing'):
                st.warning("**Missing Elements:** " + ", ".join(analysis.get('missing', [])))
        
        with st.form("enhance_resume_form"):
            st.write("**Add additional information to make your resume 100% better:**")
            
            # Contact Information (basic required fields)
            st.subheader("📞 Contact Information")
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Full Name *", placeholder="Enter your full name")
                email = st.text_input("Email *", placeholder="your.email@example.com")
                phone = st.text_input("Phone *", placeholder="(555) 123-4567")
            
            with col2:
                location = st.text_input("Location *", placeholder="City, State")
                linkedin = st.text_input("LinkedIn Profile", placeholder="https://linkedin.com/in/yourprofile")
            
            # ONE DESCRIPTION SECTION - All additional info in one place
            st.subheader("📝 Additional Information & Improvements")
            st.write("**Add any missing information, updates, or improvements in one place:**")
            
            additional_description = st.text_area(
                "Additional Information & Updates", 
                placeholder="""Add any missing information, updates, or improvements. For example:
- I'm graduated (update graduation status)
- Advanced Pandas and NumPy skills
- Led a team of 5 developers
- Increased sales by 30%
- AWS Certified Solutions Architect
- Published research paper on AI
- Any other missing details...""",
                height=200,
                help="Add all additional information, updates, and improvements in one place. The AI will intelligently integrate this into your resume."
            )
            
            # Template selection
            template = st.selectbox("Choose Template", 
                                  ["professional", "modern", "creative", "academic"],
                                  index=0)
            
            # Style preference
            st.subheader("🎨 Resume Style")
            style_preference = st.selectbox(
                "Resume Style:",
                [
                    "Full Professional - Corporate, formal tone",
                    "Technical Focus - Emphasize technical skills", 
                    "Achievement-Oriented - Focus on quantifiable results",
                    "Creative - Dynamic, engaging language",
                    "Academic - Research-focused, scholarly tone",
                    "Startup/Innovation - Modern, innovative tone"
                ],
                index=0
            )
            
            # Enhancement features
            st.subheader("🚀 Enhancement Features")
            enhancement_features = st.multiselect(
                "Select enhancement features:",
                ["ATS Optimization", "Action Verbs", "Quantifiable Achievements", "Industry Keywords", "Professional Formatting"],
                default=["ATS Optimization", "Action Verbs", "Quantifiable Achievements"]
            )
            
            submitted = st.form_submit_button("🚀 Generate Enhanced Resume", type="primary")
            
            if submitted:
                if not all([name, email, phone, location]):
                    st.error("Please fill in all required contact information")
                    return None
                
                # Collect simplified enhancement data
                enhancement_data = {
                    'name': name,
                    'email': email,
                    'phone': phone,
                    'location': location,
                    'linkedin': linkedin,
                    'template': template,
                    'additional_description': additional_description,
                    'enhancement_features': enhancement_features,
                    'style_preference': style_preference,
                    'original_text': original_text,
                    'analysis': analysis
                }
                
                return enhancement_data
        
        return None
    
    def display_integration_plan(self, integration_plan):
        """Display the integration plan to user for review"""
        st.subheader("🧠 Integration Plan")
        
        # Show enhancement strategy
        st.info(f"**Enhancement Strategy:** {integration_plan.get('enhancement_strategy', 'No strategy provided')}")
        
        # Show priority updates
        if integration_plan.get('priority_updates'):
            st.subheader("🎯 Priority Updates")
            for i, update in enumerate(integration_plan['priority_updates'], 1):
                st.write(f"{i}. {update}")
        
        # Show updates needed
        if integration_plan.get('updates_needed'):
            st.subheader("📝 Updates Needed")
            for update in integration_plan['updates_needed']:
                with st.expander(f"Update: {update.get('section', 'Unknown Section')}"):
                    st.write(f"**Current:** {update.get('current_text', 'N/A')}")
                    st.write(f"**New:** {update.get('new_text', 'N/A')}")
                    st.write(f"**Reason:** {update.get('reason', 'N/A')}")
        
        # Show integrations
        if integration_plan.get('integrations'):
            st.subheader("🔗 Integrations")
            for integration in integration_plan['integrations']:
                with st.expander(f"Integrate: {integration.get('section', 'Unknown Section')}"):
                    st.write(f"**Method:** {integration.get('integration_method', 'N/A')}")
                    st.write(f"**Content:** {integration.get('additional_content', 'N/A')}")
                    st.write(f"**Placement:** {integration.get('placement', 'N/A')}")
        
        # Show style changes
        if integration_plan.get('style_changes'):
            st.subheader("🎨 Style Changes")
            for change in integration_plan['style_changes']:
                with st.expander(f"Style: {change.get('element', 'Unknown Element')}"):
                    st.write(f"**Current:** {change.get('current_style', 'N/A')}")
                    st.write(f"**New:** {change.get('new_style', 'N/A')}")
                    st.write(f"**Reason:** {change.get('reason', 'N/A')}")
        
        # Confirmation to proceed
        st.subheader("✅ Ready to Generate Enhanced Resume?")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🚀 Generate Enhanced Resume", type="primary", use_container_width=True):
                return True
        
        with col2:
            if st.button("✏️ Edit Information", type="secondary", use_container_width=True):
                return False
        
        return None
    
    def _parse_resume_sections(self, resume_text):
        """Parse resume text to extract different sections"""
        sections = {}
        
        if not resume_text or not isinstance(resume_text, str):
            return sections
        
        # Extract name (usually first line or after "Name:")
        name_patterns = [
            r'^([A-Z][A-Z\s]+[A-Z])(?:\n|$)',  # All caps names
            r'(?:Name:?\s*)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            r'([A-Z][a-z]+\s+[A-Z][a-z]+)'
        ]
        
        for pattern in name_patterns:
            name_match = re.search(pattern, resume_text, re.MULTILINE)
            if name_match:
                sections['name'] = name_match.group(1).strip()
                break
        
        # Extract email
        email_match = re.search(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', resume_text)
        if email_match:
            sections['email'] = email_match.group(1)
        
        # Extract phone
        phone_patterns = [
            r'(\+\d{1,3}[-.\s]?\d{1,4}[-.\s]?\d{1,4}[-.\s]?\d{1,4})',  # International format
            r'(\+?1?[-.\s]?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4})',
            r'(\d{3}[-.\s]?\d{3}[-.\s]?\d{4})',
            r'(\(\d{3}\)\s?\d{3}[-.\s]?\d{4})'
        ]
        
        for pattern in phone_patterns:
            phone_match = re.search(pattern, resume_text)
            if phone_match:
                sections['phone'] = phone_match.group(1)
                break
        
        # Extract LinkedIn
        linkedin_match = re.search(r'(https?://(?:www\.)?linkedin\.com/in/[a-zA-Z0-9-]+)', resume_text)
        if linkedin_match:
            sections['linkedin'] = linkedin_match.group(1)
        
        # Extract location (look for city names after email/phone)
        location_patterns = [
            r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\s*\|\s*\+?[\d\s\-\(\)]+\s*\|\s*([A-Za-z]+)',  # After email | phone | location
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z]{2})',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z][a-z]+)',
            r'(Location:?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*))'
        ]
        
        for pattern in location_patterns:
            location_match = re.search(pattern, resume_text)
            if location_match:
                sections['location'] = location_match.group(1).replace('Location:', '').strip()
                break
        
        # Extract sections using improved patterns
        section_patterns = {
            'summary': [
                r'(?i)(?:summary|objective|profile|about)[:\s]*\n?(.*?)(?=\n\s*(?:education|experience|skills|projects|certifications|achievements|\n\n|\Z))',
                r'(?i)(?:professional\s+summary|career\s+summary)[:\s]*\n?(.*?)(?=\n\s*(?:education|experience|skills|projects|certifications|achievements|\n\n|\Z))'
            ],
            'education': [
                r'(?i)(?:education|academic|degree)[:\s]*\n?(.*?)(?=\n\s*(?:experience|skills|projects|certifications|achievements|\n\n|\Z))',
                r'(?i)(?:university|college|school)[:\s]*\n?(.*?)(?=\n\s*(?:experience|skills|projects|certifications|achievements|\n\n|\Z))'
            ],
            'experience': [
                r'(?i)(?:experience|employment|work\s+history|professional\s+experience)[:\s]*\n?(.*?)(?=\n\s*(?:skills|projects|certifications|achievements|\n\n|\Z))',
                r'(?i)(?:work\s+experience|career\s+history)[:\s]*\n?(.*?)(?=\n\s*(?:skills|projects|certifications|achievements|\n\n|\Z))'
            ],
            'skills': [
                r'(?i)(?:skills|technical\s+skills|competencies|expertise)[:\s]*\n?(.*?)(?=\n\s*(?:projects|certifications|achievements|\n\n|\Z))',
                r'(?i)(?:core\s+competencies|technical\s+expertise)[:\s]*\n?(.*?)(?=\n\s*(?:projects|certifications|achievements|\n\n|\Z))'
            ],
            'projects': [
                r'(?i)(?:projects|portfolio|work\s+samples)[:\s]*\n?(.*?)(?=\n\s*(?:certifications|achievements|\n\n|\Z))',
                r'(?i)(?:key\s+projects|notable\s+projects)[:\s]*\n?(.*?)(?=\n\s*(?:certifications|achievements|\n\n|\Z))'
            ],
            'certifications': [
                r'(?i)(?:certifications|certificates|credentials)[:\s]*\n?(.*?)(?=\n\s*(?:achievements|\n\n|\Z))',
                r'(?i)(?:professional\s+certifications|licenses)[:\s]*\n?(.*?)(?=\n\s*(?:achievements|\n\n|\Z))'
            ],
            'achievements': [
                r'(?i)(?:achievements|accomplishments|awards|honors)[:\s]*\n?(.*?)(?=\n\n|\Z)',
                r'(?i)(?:key\s+achievements|notable\s+accomplishments)[:\s]*\n?(.*?)(?=\n\n|\Z)'
            ]
        }
        
        for section, patterns in section_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, resume_text, re.DOTALL | re.IGNORECASE)
                if match:
                    content = match.group(1).strip()
                    if content and len(content) > 10:  # Only include substantial content
                        sections[section] = content
                        break
        
        return sections
    
    def _convert_parsed_struct_to_sections(self, parsed_struct):
        """Convert parsed structure to sections format for form"""
        sections = {}
        
        # Convert parsed structure to form sections
        sections['name'] = parsed_struct.get('name', '')
        sections['email'] = parsed_struct.get('contact', {}).get('email', '')
        sections['phone'] = parsed_struct.get('contact', {}).get('phone', '')
        sections['summary'] = parsed_struct.get('summary', '')
        
        # Convert education list to text
        education_list = parsed_struct.get('education', [])
        if education_list:
            education_text = []
            for edu in education_list:
                edu_text = edu.get('degree', '')
                if edu.get('institution'):
                    edu_text += f" - {edu['institution']}"
                if edu.get('year'):
                    edu_text += f" ({edu['year']})"
                education_text.append(edu_text)
            sections['education'] = '\\n'.join(education_text)
        else:
            sections['education'] = ''
        
        # Convert experiences list to text
        experiences_list = parsed_struct.get('experiences', [])
        if experiences_list:
            experience_text = []
            for exp in experiences_list:
                exp_text = f"{exp.get('title', '')} - {exp.get('company', '')}"
                if exp.get('start') or exp.get('end'):
                    dates = f" ({exp.get('start', '')} - {exp.get('end', '')})"
                    exp_text += dates
                experience_text.append(exp_text)
                
                # Add bullets
                for bullet in exp.get('bullets', []):
                    experience_text.append(f"• {bullet}")
            sections['experience'] = '\\n'.join(experience_text)
        else:
            sections['experience'] = ''
        
        # Convert skills list to text
        skills_list = parsed_struct.get('skills', [])
        sections['skills'] = ', '.join(skills_list) if skills_list else ''
        
        # Convert projects list to text
        projects_list = parsed_struct.get('projects', [])
        if projects_list:
            project_text = []
            for proj in projects_list:
                proj_text = f"{proj.get('name', '')}: {proj.get('description', '')}"
                if proj.get('technologies'):
                    proj_text += f" (Technologies: {', '.join(proj['technologies'])})"
                project_text.append(proj_text)
            sections['projects'] = '\\n'.join(project_text)
        else:
            sections['projects'] = ''
        
        # Convert certifications list to text
        certs_list = parsed_struct.get('certifications', [])
        sections['certifications'] = '\\n'.join(certs_list) if certs_list else ''
        
        return sections
    
    def generate_direct_enhanced_resume(self, enhancement_data):
        """Generate enhanced resume directly with simplified approach"""
        st.info("🚀 Creating your enhanced resume...")
        
        # Extract data
        original_text = enhancement_data['original_text']
        analysis = enhancement_data.get('analysis', {})
        additional_description = enhancement_data.get('additional_description', '')
        enhancement_features = enhancement_data.get('enhancement_features', [])
        style_preference = enhancement_data.get('style_preference', 'Full Professional')
        
        # Create direct prompt for resume generation
        direct_prompt = PromptTemplate(
            input_variables=["original_text", "name", "email", "phone", "location", "linkedin", 
                           "additional_description", "enhancement_features", "style_preference", 
                           "template", "analysis"],
            template="""
            Create a perfect, enhanced resume by intelligently integrating the original resume with additional information.
            
            ORIGINAL RESUME:
            {original_text}
            
            CONTACT INFORMATION:
            Name: {name}
            Email: {email}
            Phone: {phone}
            Location: {location}
            LinkedIn: {linkedin}
            
            ADDITIONAL INFORMATION & UPDATES:
            {additional_description}
            
            CURRENT ANALYSIS:
            Present: {analysis_present}
            Missing: {analysis_missing}
            Quality: {analysis_quality}
            
            ENHANCEMENT FEATURES: {enhancement_features}
            STYLE PREFERENCE: {style_preference}
            TEMPLATE: {template}
            
            CRITICAL INSTRUCTIONS:
            1. INTELLIGENT INTEGRATION - Don't just append additional info, integrate it smartly:
               - If user says "I'm graduated", update "Final Year Student" to "Recent Graduate"
               - If user adds skills, merge them intelligently with existing skills
               - If user provides achievements, integrate them into relevant experience sections
               - Update any status changes mentioned in additional information
            
            2. APPLY ENHANCEMENT FEATURES:
               - ATS Optimization: Use industry keywords, proper formatting, clear sections
               - Action Verbs: Use strong action verbs (developed, implemented, led, etc.)
               - Quantifiable Achievements: Add metrics and numbers where possible
               - Industry Keywords: Include relevant technical and industry terms
               - Professional Formatting: Clean, organized, professional structure
            
            3. APPLY STYLE PREFERENCE:
               - Full Professional: Corporate, formal, business-focused language
               - Technical Focus: Emphasize technical skills, tools, methodologies
               - Achievement-Oriented: Focus on quantifiable results and impact
               - Creative: Dynamic, engaging, innovative language
               - Academic: Research-focused, scholarly tone
               - Startup/Innovation: Modern, agile, innovative approach
            
            4. Make SMART UPDATES based on additional information:
               - Update graduation status if mentioned
               - Enhance skill levels if specified
               - Add missing achievements and metrics
               - Improve professional summary with new information
               - Integrate certifications and projects intelligently
            
            5. Create a cohesive, well-structured resume that flows naturally
            6. Ensure the resume is comprehensive and ready for job applications
            
            Generate the enhanced resume now:
            """
        )
        
        try:
            # Prepare analysis data
            analysis_present = ', '.join(analysis.get('present', [])) if analysis.get('present') else 'Not analyzed'
            analysis_missing = ', '.join(analysis.get('missing', [])) if analysis.get('missing') else 'Not analyzed'
            analysis_quality = analysis.get('overall_quality', 'Unknown')
            enhancement_features_str = ', '.join(enhancement_features) if enhancement_features else 'General improvement'
            
            # Generate enhanced resume
            prompt_text = direct_prompt.format(
                original_text=original_text,
                name=enhancement_data['name'],
                email=enhancement_data['email'],
                phone=enhancement_data['phone'],
                location=enhancement_data['location'],
                linkedin=enhancement_data['linkedin'],
                additional_description=additional_description,
                enhancement_features=enhancement_features_str,
                style_preference=style_preference,
                template=enhancement_data.get('template', 'professional'),
                analysis_present=analysis_present,
                analysis_missing=analysis_missing,
                analysis_quality=analysis_quality
            )
            
            # Generate enhanced resume
            response = self.llm.invoke(prompt_text)
            if hasattr(response, 'content'):
                enhanced_resume = response.content
            elif hasattr(response, 'text'):
                enhanced_resume = response.text
            else:
                enhanced_resume = str(response)
            
            return enhanced_resume
            
        except Exception as e:
            st.error(f"Error creating enhanced resume: {str(e)}")
            return None
    
    def calculate_resume_score(self, resume_text):
        """Calculate ATS score for the updated resume"""
        # Parse resume to get structured data
        parsed_struct = parse_resume(resume_text=resume_text)
        ats_result = calculate_ats_score(parsed_struct)
        ats_score = ats_result.get('score', 0.0)
        
        # Additional scoring factors
        content_quality = self._assess_content_quality(resume_text)
        formatting_score = self._assess_formatting(resume_text)
        keyword_density = self._assess_keyword_density(resume_text)
        
        # Calculate weighted score
        total_score = (
            ats_score * RESUME_SCORE_WEIGHTS['ats_compatibility'] +
            content_quality * RESUME_SCORE_WEIGHTS['content_quality'] +
            formatting_score * RESUME_SCORE_WEIGHTS['formatting'] +
            keyword_density * RESUME_SCORE_WEIGHTS['keyword_density']
        )
        
        return {
            'total_score': total_score,
            'ats_score': ats_score,
            'content_quality': content_quality,
            'formatting': formatting_score,
            'keyword_density': keyword_density
        }
    
    def _assess_content_quality(self, resume_text):
        """Assess content quality of resume"""
        score = 0
        
        # Check for quantifiable achievements
        if any(word in resume_text.lower() for word in ['%', 'increased', 'decreased', 'improved', 'reduced']):
            score += 25
        
        # Check for action verbs
        action_verbs = ['developed', 'created', 'implemented', 'managed', 'led', 'designed', 'built', 'optimized']
        if any(verb in resume_text.lower() for verb in action_verbs):
            score += 25
        
        # Check for specific skills
        if len(resume_text.split()) > 200:
            score += 25
        
        # Check for professional language
        if any(word in resume_text.lower() for word in ['experience', 'skills', 'achievements', 'responsibilities']):
            score += 25
        
        return min(score, 100)
    
    def _assess_formatting(self, resume_text):
        """Assess formatting quality"""
        score = 0
        
        # Check for proper section headers
        sections = ['education', 'experience', 'skills', 'projects', 'certifications']
        found_sections = sum(1 for section in sections if section in resume_text.lower())
        score += (found_sections / len(sections)) * 50
        
        # Check for bullet points
        if '•' in resume_text or '-' in resume_text:
            score += 25
        
        # Check for consistent formatting
        if resume_text.count('\n') > 10:  # Adequate line breaks
            score += 25
        
        return min(score, 100)
    
    def _assess_keyword_density(self, resume_text):
        """Assess keyword density"""
        from config import ATS_KEYWORDS
        
        resume_lower = resume_text.lower()
        keyword_count = sum(1 for keyword in ATS_KEYWORDS if keyword in resume_lower)
        
        # Calculate density score
        density_score = (keyword_count / len(ATS_KEYWORDS)) * 100
        return min(density_score, 100)
    
    def save_enhanced_resume(self, user_id, enhancement_data, enhanced_resume, scores, analysis=None):
        """Save enhanced resume to database with enhanced payload"""
        # Parse the generated resume to get structured data
        parsed_struct = parse_resume(resume_text=enhanced_resume)
        
        # Get embeddings for the resume
        embeddings = get_embeddings(enhanced_resume)
        embeddings_id = f"resume_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Prepare resume data for database
        resume_data = {
            'name': enhancement_data['name'],
            'email': enhancement_data['email'],
            'phone': enhancement_data['phone'],
            'location': enhancement_data['location'],
            'linkedin': enhancement_data['linkedin'],
            'template': enhancement_data['template'],
            'generated_resume': enhanced_resume,
            'ats_score': scores['total_score'],
            'parsed_struct': parsed_struct,
            'embeddings_id': embeddings_id,
            'analysis': analysis,
            'enhancement_focus': enhancement_data.get('enhancement_focus', [])
        }
        
        # Save to database
        resume_id = self.db.save_resume(user_id, resume_data)
        
        # Return enhanced payload
        return {
            'resume_id': resume_id,
            'parsed_resume_struct': parsed_struct,
            'embeddings_id': embeddings_id,
            'ats_score': scores['total_score'],
            'generated_resume': enhanced_resume,
            'scores': scores,
            'analysis': analysis
        }
    
    def display_enhanced_resume_results(self, enhanced_resume, scores, analysis):
        """Display enhanced resume and scores"""
        st.success("🎉 Resume enhanced successfully!")
        
        # Show improvement summary
        if analysis:
            st.subheader("📈 Improvement Summary")
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Original Quality", analysis.get('overall_quality', 'Unknown').title())
                st.metric("Original ATS Readiness", analysis.get('ats_readiness', 'Unknown').title())
            
            with col2:
                st.metric("Enhanced Score", f"{scores['total_score']:.1f}/100")
                st.metric("ATS Compatibility", f"{scores['ats_score']:.1f}/100")
        
        # Display scores
        st.subheader("📊 Enhanced Resume Analysis")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Overall Score", f"{scores['total_score']:.1f}/100")
        
        with col2:
            st.metric("ATS Compatibility", f"{scores['ats_score']:.1f}/100")
        
        with col3:
            st.metric("Content Quality", f"{scores['content_quality']:.1f}/100")
        
        with col4:
            st.metric("Formatting", f"{scores['formatting']:.1f}/100")
        
        # Display score breakdown
        st.subheader("Score Breakdown")
        st.write(f"**Overall Score:** {display_score(scores['total_score'])}")
        st.write(f"**ATS Compatibility:** {display_score(scores['ats_score'])}")
        st.write(f"**Content Quality:** {display_score(scores['content_quality'])}")
        st.write(f"**Formatting:** {display_score(scores['formatting'])}")
        st.write(f"**Keyword Density:** {display_score(scores['keyword_density'])}")
        
        # Display enhanced resume
        st.subheader("📄 Your Enhanced Resume")
        st.text_area("Enhanced Resume Preview", enhanced_resume, height=600)
        
        # Download option
        st.download_button(
            label="📥 Download Enhanced Resume",
            data=enhanced_resume,
            file_name="enhanced_resume.txt",
            mime="text/plain"
        )
    
    def save_updated_resume(self, user_id, updated_data, generated_resume, scores, parsed_struct=None):
        """Save updated resume to database with enhanced payload"""
        # Parse the generated resume to get structured data
        if not parsed_struct:
            parsed_struct = parse_resume(resume_text=generated_resume)
        
        # Get embeddings for the resume
        embeddings = get_embeddings(generated_resume)
        embeddings_id = f"resume_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Prepare resume data for database
        updated_data['generated_resume'] = generated_resume
        updated_data['ats_score'] = scores['total_score']
        updated_data['parsed_struct'] = parsed_struct
        updated_data['embeddings_id'] = embeddings_id
        
        # Save to database
        resume_id = self.db.save_resume(user_id, updated_data)
        
        # Return enhanced payload
        return {
            'resume_id': resume_id,
            'parsed_resume_struct': parsed_struct,
            'embeddings_id': embeddings_id,
            'ats_score': scores['total_score'],
            'generated_resume': generated_resume,
            'scores': scores
        }
    
    def display_updated_resume_results(self, generated_resume, scores):
        """Display updated resume and scores"""
        st.success("✅ Resume updated successfully!")
        
        # Display scores
        st.subheader("📊 Updated Resume Analysis")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Overall Score", f"{scores['total_score']:.1f}/100")
        
        with col2:
            st.metric("ATS Compatibility", f"{scores['ats_score']:.1f}/100")
        
        with col3:
            st.metric("Content Quality", f"{scores['content_quality']:.1f}/100")
        
        with col4:
            st.metric("Formatting", f"{scores['formatting']:.1f}/100")
        
        # Display score breakdown
        st.subheader("Score Breakdown")
        st.write(f"**Overall Score:** {display_score(scores['total_score'])}")
        st.write(f"**ATS Compatibility:** {display_score(scores['ats_score'])}")
        st.write(f"**Content Quality:** {display_score(scores['content_quality'])}")
        st.write(f"**Formatting:** {display_score(scores['formatting'])}")
        st.write(f"**Keyword Density:** {display_score(scores['keyword_density'])}")
        
        # Display updated resume
        st.subheader("📄 Your Updated Resume")
        st.text_area("Updated Resume Preview", generated_resume, height=600)
        
        # Download option
        st.download_button(
            label="📥 Download Updated Resume",
            data=generated_resume,
            file_name="updated_resume.txt",
            mime="text/plain"
        )
    
    def run(self):
        """Main function to run simplified resume upload and enhancement"""
        st.title("📤 Upload & Enhance Resume")
        
        # Get user ID
        user_id = get_user_id()
        
        # Step 1: Upload resume and get AI analysis
        original_text, analysis = self.upload_resume_form()
        
        if original_text:
            # Step 2: Simplified enhancement form
            enhancement_data = self.update_resume_form(original_text, analysis)
            
            if enhancement_data:
                # Step 3: Direct generation - no middle steps
                enhanced_resume = self.generate_direct_enhanced_resume(enhancement_data)
                
                if enhanced_resume:
                    # Calculate scores
                    scores = self.calculate_resume_score(enhanced_resume)
                    
                    # Save to database and get enhanced payload
                    resume_payload = self.save_enhanced_resume(user_id, enhancement_data, enhanced_resume, scores, analysis)
                    
                    # Display results
                    self.display_enhanced_resume_results(enhanced_resume, scores, analysis)
                    
                    # Store enhanced data in session for next steps
                    st.session_state['current_resume'] = enhancement_data
                    st.session_state['current_resume_id'] = resume_payload['resume_id']
                    st.session_state['current_resume_payload'] = resume_payload
                    
                    # Offer next steps with enhanced routing
                    st.subheader("🎯 Next Steps")
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if st.button("📝 Take Mock Test", type="secondary"):
                            st.session_state['next_action'] = 'mock_test'
                            st.session_state['test_resume_id'] = resume_payload['resume_id']
                            st.rerun()
                    
                    with col2:
                        if st.button("🎤 Take Mock Interview", type="secondary"):
                            st.session_state['next_action'] = 'mock_interview'
                            st.session_state['interview_resume_id'] = resume_payload['resume_id']
                            st.rerun()

def upload_and_update_resume(uploaded_file, updated_data: Dict) -> Dict:
    """
    Upload and update resume - callable from Streamlit
    
    Args:
        uploaded_file: Streamlit uploaded file object
        updated_data: Dictionary containing updated resume data
        
    Returns:
        Dict with keys: resume_id, parsed_resume_struct, embeddings_id, ats_score, generated_resume, scores
    """
    updater = ResumeUpdater()
    user_id = get_user_id()
    
    # Extract text from file
    resume_text = extract_text_from_file(uploaded_file)
    if not resume_text:
        return {"error": "Failed to extract text from file"}
    
    # Parse resume
    parsed_struct = parse_resume(resume_text=resume_text)
    
    # Generate updated resume with LLM
    updated_data['original_text'] = resume_text
    updated_resume = updater.generate_updated_resume(updated_data)
    
    if not updated_resume:
        return {"error": "Failed to generate updated resume"}
    
    # Calculate scores
    scores = updater.calculate_resume_score(updated_resume)
    
    # Save to database and return enhanced payload
    return updater.save_updated_resume(user_id, updated_data, updated_resume, scores, parsed_struct)

def main():
    """Main function for standalone execution"""
    updater = ResumeUpdater()
    updater.run()

if __name__ == "__main__":
    main()
