"""
Utility functions for the Resume + Mock Test + Mock Interview platform
"""
import re
import json
import sqlite3
import os
import tempfile
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import streamlit as st
from config import DATABASE_PATH, ATS_KEYWORDS
import openai
from openai import OpenAI
import numpy as np

def init_database():
    """Initialize SQLite database with required tables"""
    from database import CareerPlatformDB
    # Use the CareerPlatformDB class to ensure consistent schema
    db = CareerPlatformDB()
    # The CareerPlatformDB.__init__ method will handle database initialization

def save_resume(user_id: str, resume_data: Dict, ats_score: float) -> int:
    """Save resume to database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO resumes (user_id, resume_data, ats_score)
        VALUES (?, ?, ?)
    ''', (user_id, json.dumps(resume_data), ats_score))
    
    resume_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return resume_id

def get_resume(user_id: str, resume_id: Optional[int] = None) -> Dict:
    """Get resume from database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    if resume_id:
        cursor.execute('''
            SELECT * FROM resumes WHERE id = ? AND user_id = ?
        ''', (resume_id, user_id))
    else:
        cursor.execute('''
            SELECT * FROM resumes WHERE user_id = ? ORDER BY created_at DESC LIMIT 1
        ''', (user_id,))
    
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return {
            'id': result[0],
            'user_id': result[1],
            'resume_data': json.loads(result[2]),
            'ats_score': result[3],
            'created_at': result[4],
            'updated_at': result[5]
        }
    return {}

def save_test(user_id: str, test_data: Dict, answers: List, score: float) -> int:
    """Save test results to database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO tests (user_id, test_data, answers, score)
        VALUES (?, ?, ?, ?)
    ''', (user_id, json.dumps(test_data), json.dumps(answers), score))
    
    test_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return test_id

def save_interview(user_id: str, questions: List, answers: List, scores: List) -> int:
    """Save interview results to database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO interviews (user_id, questions, answers, scores)
        VALUES (?, ?, ?, ?)
    ''', (user_id, json.dumps(questions), json.dumps(answers), json.dumps(scores)))
    
    interview_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return interview_id

def calculate_ats_score(resume_struct: Dict, jd_text: Optional[str] = None) -> Dict:
    """
    Calculate comprehensive ATS score with detailed breakdown
    
    Args:
        resume_struct: Parsed resume structure
        jd_text: Optional job description text for comparison
        
    Returns:
        Dict with score breakdown and details
    """
    if not resume_struct:
        return {"score": 0.0, "breakdown": {}, "details": "No resume data provided"}
    
    # Convert resume struct to text for analysis
    resume_text = _resume_struct_to_text(resume_struct)
    resume_lower = resume_text.lower()
    
    # 1. Keyword Coverage (30% weight)
    keyword_score = 0.0
    matched_keywords = []
    missing_keywords = []
    
    if jd_text:
        # Extract keywords from JD
        jd_keywords = _extract_jd_keywords(jd_text)
        for keyword in jd_keywords:
            if keyword.lower() in resume_lower:
                matched_keywords.append(keyword)
            else:
                missing_keywords.append(keyword)
        
        if jd_keywords:
            keyword_score = (len(matched_keywords) / len(jd_keywords)) * 30
    else:
        # Use default ATS keywords
        keyword_count = sum(1 for keyword in ATS_KEYWORDS if keyword.lower() in resume_lower)
        keyword_score = min(keyword_count / len(ATS_KEYWORDS) * 30, 30)
        matched_keywords = [kw for kw in ATS_KEYWORDS if kw.lower() in resume_lower]
    
    # 2. Embedding Similarity (50% weight) - if JD provided
    embedding_score = 0.0
    if jd_text:
        try:
            resume_embedding = get_embedding(resume_text)
            jd_embedding = get_embedding(jd_text)
            if resume_embedding and jd_embedding:
                similarity = calculate_similarity(resume_embedding, jd_embedding)
                embedding_score = similarity * 50
        except Exception as e:
            print(f"Error calculating embedding similarity: {e}")
            embedding_score = 25  # Default middle score
    else:
        embedding_score = 25  # Default middle score when no JD
    
    # 3. Structure/Form (20% weight)
    structure_score = 0.0
    structure_details = {}
    
    # Check required fields
    if resume_struct.get('name'):
        structure_score += 2
        structure_details['name'] = True
    if resume_struct.get('contact', {}).get('email'):
        structure_score += 2
        structure_details['email'] = True
    if resume_struct.get('contact', {}).get('phone'):
        structure_score += 2
        structure_details['phone'] = True
    if resume_struct.get('experiences'):
        structure_score += 4
        structure_details['experience'] = True
    if resume_struct.get('education'):
        structure_score += 4
        structure_details['education'] = True
    if resume_struct.get('skills'):
        structure_score += 3
        structure_details['skills'] = True
    if resume_struct.get('summary'):
        structure_score += 3
        structure_details['summary'] = True
    
    # Calculate total score
    total_score = keyword_score + embedding_score + structure_score
    
    return {
        "score": min(total_score, 100),
        "breakdown": {
            "keyword_coverage": keyword_score,
            "embedding_similarity": embedding_score,
            "structure_form": structure_score
        },
        "details": {
            "matched_keywords": matched_keywords,
            "missing_keywords": missing_keywords,
            "structure_details": structure_details
        }
    }

def _resume_struct_to_text(resume_struct: Dict) -> str:
    """Convert resume structure to text for analysis"""
    text_parts = []
    
    if resume_struct.get('name'):
        text_parts.append(resume_struct['name'])
    
    if resume_struct.get('summary'):
        text_parts.append(resume_struct['summary'])
    
    if resume_struct.get('experiences'):
        for exp in resume_struct['experiences']:
            if isinstance(exp, dict):
                if exp.get('title'):
                    text_parts.append(exp['title'])
                if exp.get('company'):
                    text_parts.append(exp['company'])
                if exp.get('bullets'):
                    text_parts.extend(exp['bullets'])
    
    if resume_struct.get('skills'):
        if isinstance(resume_struct['skills'], list):
            text_parts.extend(resume_struct['skills'])
        else:
            text_parts.append(str(resume_struct['skills']))
    
    if resume_struct.get('education'):
        for edu in resume_struct['education']:
            if isinstance(edu, dict):
                if edu.get('degree'):
                    text_parts.append(edu['degree'])
                if edu.get('institution'):
                    text_parts.append(edu['institution'])
    
    return " ".join(text_parts)

def _extract_jd_keywords(jd_text: str) -> List[str]:
    """Extract keywords from job description"""
    keywords = []
    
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
        keywords.extend(matches)
    
    # Soft skills
    soft_skills = ['leadership', 'communication', 'teamwork', 'problem solving', 'analytical', 'creative']
    for skill in soft_skills:
        if skill.lower() in jd_text.lower():
            keywords.append(skill)
    
    return list(set(keywords))  # Remove duplicates

def extract_text_from_file(file) -> str:
    """Extract text from uploaded file with improved error handling"""
    try:
        if file.type == "application/pdf":
            return _extract_pdf_text(file)
        elif file.type in ["application/vnd.openxmlformats-officedocument.wordprocessingml.document", 
                           "application/msword"]:
            return _extract_docx_text(file)
        elif file.type == "text/plain":
            return _extract_txt_text(file)
        else:
            st.error(f"Unsupported file type: {file.type}")
            return ""
    except Exception as e:
        st.error(f"Error extracting text from file: {e}")
        return ""

def _extract_pdf_text(file) -> str:
    """Extract text from PDF with improved fallback methods"""
    file.seek(0)
    text = ""
    
    # Try pdfplumber first (better text extraction)
    try:
        import pdfplumber  # type: ignore
        file.seek(0)
        with pdfplumber.open(file) as pdf:
            for page_num, page in enumerate(pdf.pages):
                try:
                    # Try multiple extraction methods
                    page_text = page.extract_text()
                    if not page_text or len(page_text.strip()) < 10:
                        # Fallback to words extraction
                        words = page.extract_words()
                        if words:
                            page_text = " ".join([word['text'] for word in words])
                    
                    if page_text and len(page_text.strip()) > 5:
                        text += page_text + "\n"
                except Exception as e:
                    print(f"Error extracting text from page {page_num}: {e}")
                    continue
        if text.strip():
            return text.strip()
    except ImportError:
        print("pdfplumber not available, trying PyPDF2")
    except Exception as e:
        print(f"pdfplumber failed: {e}")
    
    # Try PyPDF2 as fallback
    try:
        import PyPDF2
        file.seek(0)
        pdf_reader = PyPDF2.PdfReader(file)
        for page_num, page in enumerate(pdf_reader.pages):
            try:
                page_text = page.extract_text()
                if page_text and len(page_text.strip()) > 5:
                    text += page_text + "\n"
            except Exception as e:
                print(f"Error extracting text from page {page_num}: {e}")
                continue
        if text.strip():
            return text.strip()
    except Exception as e:
        print(f"PyPDF2 failed: {e}")
    
    # Last resort: try to extract any readable text
    try:
        file.seek(0)
        raw_data = file.read()
        # Try to extract text using basic string operations
        import re
        # Look for readable text patterns
        text_patterns = re.findall(r'[A-Za-z][A-Za-z0-9\s,.-]{10,}', str(raw_data))
        if text_patterns:
            return " ".join(text_patterns[:50])  # Limit to first 50 patterns
    except Exception as e:
        print(f"Raw text extraction failed: {e}")
    
    return text.strip()

def _extract_docx_text(file) -> str:
    """Extract text from DOCX file with improved extraction"""
    file.seek(0)
    try:
        from docx import Document
        doc = Document(file)
        text = ""
        
        # Extract from paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text += paragraph.text.strip() + "\n"
        
        # Extract from tables if present
        for table in doc.tables:
            for row in table.rows:
                row_text = []
                for cell in row.cells:
                    if cell.text.strip():
                        row_text.append(cell.text.strip())
                if row_text:
                    text += " | ".join(row_text) + "\n"
        
        # Extract from headers and footers
        for section in doc.sections:
            if section.header:
                for paragraph in section.header.paragraphs:
                    if paragraph.text.strip():
                        text += paragraph.text.strip() + "\n"
            if section.footer:
                for paragraph in section.footer.paragraphs:
                    if paragraph.text.strip():
                        text += paragraph.text.strip() + "\n"
        
        return text.strip()
    except Exception as e:
        print(f"Error extracting DOCX text: {e}")
        return ""

def _extract_txt_text(file) -> str:
    """Extract text from TXT file with encoding detection"""
    file.seek(0)
    encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
    
    for encoding in encodings:
        try:
            file.seek(0)
            return str(file.read(), encoding).strip()
        except UnicodeDecodeError:
            continue
    
    # If all encodings fail, try with error handling
    file.seek(0)
    try:
        return str(file.read(), 'utf-8', errors='ignore').strip()
    except Exception as e:
        print(f"Error extracting TXT text: {e}")
        return ""

def format_resume_for_display(resume_data: Dict) -> str:
    """Format resume data for display"""
    formatted = f"""
# {resume_data.get('name', 'Resume')}

## Contact Information
- **Email:** {resume_data.get('email', 'N/A')}
- **Phone:** {resume_data.get('phone', 'N/A')}
- **Location:** {resume_data.get('location', 'N/A')}
- **LinkedIn:** {resume_data.get('linkedin', 'N/A')}

## Professional Summary
{resume_data.get('summary', 'N/A')}

## Education
{resume_data.get('education', 'N/A')}

## Experience
{resume_data.get('experience', 'N/A')}

## Skills
{resume_data.get('skills', 'N/A')}

## Projects
{resume_data.get('projects', 'N/A')}

## Certifications
{resume_data.get('certifications', 'N/A')}

## Achievements
{resume_data.get('achievements', 'N/A')}
"""
    return formatted

def get_user_id() -> str:
    """Get or create user ID for session"""
    if 'user_id' not in st.session_state:
        st.session_state.user_id = f"user_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    return st.session_state.user_id

def display_score(score: float, max_score: float = 100) -> str:
    """Display score with color coding"""
    percentage = (score / max_score) * 100
    
    if percentage >= 80:
        return f"🟢 **{score:.1f}/{max_score}** (Excellent)"
    elif percentage >= 60:
        return f"🟡 **{score:.1f}/{max_score}** (Good)"
    else:
        return f"🔴 **{score:.1f}/{max_score}** (Needs Improvement)"

def parse_resume(file_path: str = None, resume_text: str = None) -> Dict[str, Any]:
    """
    Parse resume from file or text and extract structured information with confidence scoring
    
    Args:
        file_path: Path to resume file (PDF, DOCX, TXT)
        resume_text: Raw resume text (if file_path not provided)
        
    Returns:
        Dict with keys: name, contact, summary, experiences, education, skills, projects, 
        certifications, raw_text, parsing_issues
    """
    # Extract text from file if path provided
    if file_path and os.path.exists(file_path):
        resume_text = extract_text_from_file_path(file_path)
    elif file_path:
        return {"parsing_issues": ["File not found"]}
    
    if not resume_text:
        return {"parsing_issues": ["No text provided"]}
    
    # Normalize and clean the text
    normalized_text = normalize_text(resume_text)
    
    # Split into sections
    sections = split_into_sections(normalized_text)
    
    # Remove duplicates and noise
    sections = dedupe_sections(sections)
    
    # Initialize result structure
    result = {
        "name": "",
        "contact": {"email": "", "phone": "", "location": "", "linkedin": None},
        "summary": "",
        "experiences": [],
        "education": [],
        "skills": [],
        "projects": [],
        "certifications": [],
        "raw_text": normalized_text,
        "parsing_issues": []
    }
    
    # Extract contact information with confidence
    contact_info, contact_confidence = extract_contact(normalized_text)
    result["contact"].update(contact_info)
    result["name"] = contact_info.get("name", "")
    
    if contact_confidence < 0.6:
        result["parsing_issues"].append("low_confidence_contact")
    
    # Extract skills with enhanced detection
    skills_section = (sections.get('skills', '') or 
                     sections.get('technical_skills', '') or 
                     sections.get('technical skills', '') or 
                     sections.get('technical_competencies', '') or
                     sections.get('technical competencies', '') or
                     sections.get('core_skills', '') or
                     sections.get('core skills', '') or
                     sections.get('key_skills', '') or
                     sections.get('key skills', '') or
                     sections.get('programming_skills', '') or
                     sections.get('programming skills', '') or
                     sections.get('software_skills', '') or
                     sections.get('software skills', '') or
                     sections.get('technical_expertise', '') or
                     sections.get('technical expertise', ''))
    
    if skills_section:
        skills, skills_confidence = extract_skills(skills_section)
        result["skills"] = skills
        if skills_confidence < 0.6:
            result["parsing_issues"].append("low_confidence_skills")
    else:
        # If no dedicated skills section found, search for skills in other sections
        # Search in summary and experience sections for skills
        search_sections = []
        if sections.get('summary', ''):
            search_sections.append(sections['summary'])
        if sections.get('experience', ''):
            search_sections.append(sections['experience'])
        if sections.get('projects', ''):
            search_sections.append(sections['projects'])
        
        # Combine sections to search
        search_text = '\n'.join(search_sections) if search_sections else ''
        
        if search_text:
            all_skills, all_skills_confidence = extract_skills(search_text)
            # Filter out obvious non-skills
            filtered_skills = []
            for skill in all_skills:
                skill_lower = skill.lower()
                # Skip if it looks like contact info, dates, or other non-skills
                if (not re.match(r'^\d+$', skill) and  # Not just numbers
                    not re.match(r'^[A-Z\s]+$', skill) and  # Not all caps (likely headers)
                    not re.search(r'@|\.com|\.org|\.edu', skill) and  # Not email/URL
                    not re.search(r'\d{4}', skill) and  # Not years
                    not skill_lower in ['experience', 'years', 'and', 'or', 'with', 'using', 'in', 'at', 'the', 'a', 'an'] and
                    len(skill.split()) <= 3):  # Max 3 words
                    filtered_skills.append(skill)
            
            if filtered_skills:
                result["skills"] = filtered_skills
                if all_skills_confidence < 0.6:
                    result["parsing_issues"].append("low_confidence_skills")
            else:
                result["parsing_issues"].append("skills_missing")
        else:
            result["parsing_issues"].append("skills_missing")
    
    # Extract education
    education_section = sections.get('education', '')
    if education_section:
        education, education_confidence = extract_education(education_section)
        result["education"] = education
        if education_confidence < 0.6:
            result["parsing_issues"].append("low_confidence_education")
    else:
        result["parsing_issues"].append("education_missing")
    
    # Extract work experience
    experience_section = sections.get('experience', '') or sections.get('work experience', '')
    if experience_section:
        experiences, experience_confidence = extract_experience(experience_section)
        result["experiences"] = experiences
        if experience_confidence < 0.6:
            result["parsing_issues"].append("low_confidence_experience")
    else:
        result["parsing_issues"].append("experience_missing")
    
    # Extract projects
    projects_section = sections.get('projects', '') or sections.get('project', '')
    if projects_section:
        projects, projects_confidence = extract_projects(projects_section)
        result["projects"] = projects
        if projects_confidence < 0.6:
            result["parsing_issues"].append("low_confidence_projects")
    
    # Extract certifications
    cert_section = sections.get('certifications', '') or sections.get('certificates', '')
    if cert_section:
        certifications, cert_confidence = extract_certifications(cert_section)
        result["certifications"] = certifications
        if cert_confidence < 0.6:
            result["parsing_issues"].append("low_confidence_certifications")
    
    # Extract summary
    summary_section = sections.get('summary', '') or sections.get('profile', '') or sections.get('objective', '')
    if summary_section:
        result["summary"] = summary_section.strip()
    else:
        # Fallback: use first paragraph as summary
        paragraphs = [p.strip() for p in normalized_text.split('\n\n') if p.strip()]
        if paragraphs:
            result["summary"] = paragraphs[0]
    
    return result

def _extract_email(text: str) -> str:
    """Extract email address from text"""
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    matches = re.findall(email_pattern, text)
    return matches[0] if matches else ""

def _extract_phone(text: str) -> str:
    """Extract phone number from text"""
    phone_patterns = [
        r'\+?1?[-.\s]?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',
        r'\+?[0-9]{1,3}[-.\s]?[0-9]{3,4}[-.\s]?[0-9]{3,4}[-.\s]?[0-9]{3,4}',
        r'\([0-9]{3}\)\s?[0-9]{3}-[0-9]{4}'
    ]
    
    for pattern in phone_patterns:
        matches = re.findall(pattern, text)
        if matches:
            return matches[0] if isinstance(matches[0], str) else ''.join(matches[0])
    return ""

def _extract_name(text: str) -> str:
    """Extract name using first line heuristic"""
    lines = text.split('\n')
    for line in lines[:5]:  # Check first 5 lines
        line = line.strip()
        if line and len(line.split()) <= 4 and not any(char.isdigit() for char in line):
            # Check if it looks like a name (no numbers, reasonable length)
            if re.match(r'^[A-Za-z\s.-]+$', line):
                return line
    return ""

def _extract_education(text: str) -> List[Dict]:
    """Extract education information"""
    education = []
    
    # Look for education section
    education_section = _extract_section(text, ['education', 'academic', 'qualification'])
    
    if education_section:
        # Extract degree and institution patterns
        degree_patterns = [
            r'(Bachelor|Master|PhD|Doctor|Associate|Certificate|Diploma)[^\n]*',
            r'(B\.?S\.?|M\.?S\.?|B\.?A\.?|M\.?A\.?|Ph\.?D\.?)[^\n]*'
        ]
        
        for pattern in degree_patterns:
            matches = re.findall(pattern, education_section, re.IGNORECASE)
            for match in matches:
                education.append({
                    "degree": match.strip(),
                    "institution": "",
                    "year": _extract_year(match)
                })
    
    return education

def _extract_experiences(text: str) -> List[Dict]:
    """Extract work experience information"""
    experiences = []
    
    # Look for experience section
    experience_section = _extract_section(text, ['experience', 'work history', 'employment', 'professional'])
    
    if experience_section:
        # Split by common job separators
        job_blocks = re.split(r'\n\s*\n|' + chr(8226) + r'|' + chr(8211) + r'|' + chr(8212) + r'', experience_section)
        
        for block in job_blocks:
            if len(block.strip()) > 20:  # Minimum length for a job entry
                experience = {
                    "title": _extract_job_title(block),
                    "company": _extract_company(block),
                    "start": "",
                    "end": "",
                    "bullets": _extract_bullets(block)
                }
                
                # Extract dates
                dates = _extract_dates(block)
                if len(dates) >= 1:
                    experience["start"] = dates[0]
                if len(dates) >= 2:
                    experience["end"] = dates[1]
                
                experiences.append(experience)
    
    return experiences

def _extract_skills(text: str) -> List[str]:
    """Extract skills from text"""
    skills = []
    
    # Look for skills section
    skills_section = _extract_section(text, ['skills', 'technical skills', 'competencies', 'technologies'])
    
    if skills_section:
        # Split by common separators
        skill_items = re.split(r'[,;\n]|' + chr(8226) + r'|' + chr(8211) + r'|' + chr(8212) + r'', skills_section)
        
        for item in skill_items:
            item = item.strip()
            if item and len(item) > 1 and len(item) < 50:  # Reasonable skill length
                skills.append(item)
    
    return skills[:20]  # Limit to 20 skills

def _extract_projects(text: str) -> List[Dict]:
    """Extract project information"""
    projects = []
    
    # Look for projects section
    projects_section = _extract_section(text, ['projects', 'portfolio', 'key projects'])
    
    if projects_section:
        # Split by project separators
        project_blocks = re.split(r'\n\s*\n|' + chr(8226) + r'|' + chr(8211) + r'|' + chr(8212) + r'', projects_section)
        
        for block in project_blocks:
            if len(block.strip()) > 20:
                project = {
                    "name": _extract_project_name(block),
                    "description": block.strip(),
                    "technologies": _extract_technologies(block)
                }
                projects.append(project)
    
    return projects

def _extract_certifications(text: str) -> List[str]:
    """Extract certifications from text"""
    certifications = []
    
    # Look for certifications section
    cert_section = _extract_section(text, ['certifications', 'certificates', 'credentials', 'licenses'])
    
    if cert_section:
        # Split by common separators
        cert_items = re.split(r'\n|' + chr(8226) + r'|' + chr(8211) + r'|' + chr(8212) + r'', cert_section)
        
        for item in cert_items:
            item = item.strip()
            if item and len(item) > 5:
                certifications.append(item)
    
    return certifications

def _extract_summary(text: str) -> str:
    """Extract professional summary"""
    summary_section = _extract_section(text, ['summary', 'profile', 'objective', 'about'])
    return summary_section[:500] if summary_section else ""  # Limit length

def _extract_section(text: str, section_names: List[str]) -> str:
    """Extract a specific section from resume text"""
    text_lower = text.lower()
    
    for section_name in section_names:
        # Look for section header
        pattern = rf'{section_name}[^\n]*\n([^\n]*(?:\n(?![A-Z][^\n]*:)[^\n]*)*)'
        match = re.search(pattern, text_lower, re.IGNORECASE | re.MULTILINE)
        
        if match:
            return match.group(1).strip()
    
    return ""

def _extract_job_title(text: str) -> str:
    """Extract job title from experience block"""
    lines = text.split('\n')
    for line in lines[:3]:  # Check first 3 lines
        line = line.strip()
        if line and not any(char.isdigit() for char in line):
            return line
    return ""

def _extract_company(text: str) -> str:
    """Extract company name from experience block"""
    # Look for company patterns
    company_patterns = [
        r'at\s+([A-Za-z0-9\s&.,-]+)',
        r'@\s*([A-Za-z0-9\s&.,-]+)',
        r'([A-Za-z0-9\s&.,-]+)\s*[-–—]\s*[A-Za-z0-9\s&.,-]+'
    ]
    
    for pattern in company_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    
    return ""

def _extract_bullets(text: str) -> List[str]:
    """Extract bullet points from experience block"""
    bullets = []
    
    # Look for bullet points
    bullet_patterns = [
        r'[•·▪▫-]\s*([^\n]+)',
        r'\*\s*([^\n]+)',
        r'\d+\.\s*([^\n]+)'
    ]
    
    for pattern in bullet_patterns:
        matches = re.findall(pattern, text)
        bullets.extend([match.strip() for match in matches])
    
    return bullets

def _extract_dates(text: str) -> List[str]:
    """Extract dates from text"""
    date_patterns = [
        r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}\b',
        r'\b\d{1,2}[/-]\d{4}\b',
        r'\b\d{4}\b'
    ]
    
    dates = []
    for pattern in date_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        dates.extend(matches)
    
    return dates

def _extract_year(text: str) -> str:
    """Extract year from text"""
    year_match = re.search(r'\b(19|20)\d{2}\b', text)
    return year_match.group() if year_match else ""

def _extract_project_name(text: str) -> str:
    """Extract project name from project block"""
    lines = text.split('\n')
    for line in lines[:2]:
        line = line.strip()
        if line and len(line) < 100:
            return line
    return ""

def _extract_technologies(text: str) -> List[str]:
    """Extract technologies from project description"""
    # Common technology keywords
    tech_keywords = [
        'Python', 'JavaScript', 'Java', 'C++', 'C#', 'React', 'Angular', 'Vue',
        'Node.js', 'Django', 'Flask', 'Spring', 'SQL', 'MongoDB', 'PostgreSQL',
        'AWS', 'Azure', 'Docker', 'Kubernetes', 'Git', 'Linux', 'Windows'
    ]
    
    found_techs = []
    for tech in tech_keywords:
        if tech.lower() in text.lower():
            found_techs.append(tech)
    
    return found_techs

def get_embeddings(text: str, model: str = "text-embedding-3-small") -> List[float]:
    """Get OpenAI embeddings for text"""
    try:
        client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        response = client.embeddings.create(
            input=text,
            model=model
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"Error getting embeddings: {e}")
        return []

def get_embedding(text: str, model: str = "text-embedding-3-small") -> List[float]:
    """Get OpenAI embeddings for text (alias for get_embeddings)"""
    return get_embeddings(text, model)

def calculate_similarity(embedding1: List[float], embedding2: List[float]) -> float:
    """Calculate cosine similarity between two embeddings"""
    if not embedding1 or not embedding2 or len(embedding1) != len(embedding2):
        return 0.0
    
    import numpy as np
    
    # Convert to numpy arrays
    a = np.array(embedding1)
    b = np.array(embedding2)
    
    # Calculate cosine similarity
    dot_product = np.dot(a, b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    
    if norm_a == 0 or norm_b == 0:
        return 0.0
    
    return dot_product / (norm_a * norm_b)

# ============================================================================
# ENHANCED RESUME PARSING FUNCTIONS
# ============================================================================

def extract_text_from_file_path(file_path: str) -> str:
    """Extract text from file path (PDF, DOCX, TXT)"""
    try:
        if file_path.lower().endswith('.pdf'):
            return extract_text_from_pdf(file_path)
        elif file_path.lower().endswith(('.docx', '.doc')):
            return extract_text_from_docx(file_path)
        elif file_path.lower().endswith('.txt'):
            return extract_text_from_txt(file_path)
        else:
            print(f"Unsupported file type: {file_path}")
            return ""
    except Exception as e:
        print(f"Error extracting text from {file_path}: {e}")
        return ""

def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF with intelligent line joining"""
    text = ""
    
    # Try pdfplumber first (better text extraction)
    try:
        import pdfplumber  # type: ignore
        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                try:
                    # Try multiple extraction methods
                    page_text = page.extract_text()
                    if not page_text or len(page_text.strip()) < 10:
                        # Fallback to words extraction
                        words = page.extract_words()
                        if words:
                            page_text = " ".join([word['text'] for word in words])
                    
                    if page_text and len(page_text.strip()) > 5:
                        text += page_text + "\n"
                except Exception as e:
                    print(f"Error extracting text from page {page_num}: {e}")
                    continue
        if text.strip():
            return text.strip()
    except ImportError:
        print("pdfplumber not available, trying PyPDF2")
    except Exception as e:
        print(f"pdfplumber failed: {e}")
    
    # Try PyPDF2 as fallback
    try:
        import PyPDF2
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text and len(page_text.strip()) > 5:
                        text += page_text + "\n"
                except Exception as e:
                    print(f"Error extracting text from page {page_num}: {e}")
                    continue
        if text.strip():
            return text.strip()
    except Exception as e:
        print(f"PyPDF2 failed: {e}")
    
    return text.strip()

def extract_text_from_docx(file_path: str) -> str:
    """Extract text from DOCX file with improved extraction"""
    try:
        from docx import Document
        doc = Document(file_path)
        text = ""
        
        # Extract from paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text += paragraph.text.strip() + "\n"
        
        # Extract from tables if present
        for table in doc.tables:
            for row in table.rows:
                row_text = []
                for cell in row.cells:
                    if cell.text.strip():
                        row_text.append(cell.text.strip())
                if row_text:
                    text += " | ".join(row_text) + "\n"
        
        # Extract from headers and footers
        for section in doc.sections:
            if section.header:
                for paragraph in section.header.paragraphs:
                    if paragraph.text.strip():
                        text += paragraph.text.strip() + "\n"
            if section.footer:
                for paragraph in section.footer.paragraphs:
                    if paragraph.text.strip():
                        text += paragraph.text.strip() + "\n"
        
        return text.strip()
    except Exception as e:
        print(f"Error extracting DOCX text: {e}")
        return ""

def extract_text_from_txt(file_path: str) -> str:
    """Extract text from TXT file with encoding detection"""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
            return f.read().strip()
    except Exception as e:
        print(f"Error extracting TXT text: {e}")
        return ""

def normalize_text(raw_text: str) -> str:
    """Normalize and clean text with intelligent line joining and de-hyphenation"""
    if not raw_text:
        return ""
    
    # Replace line endings
    text = raw_text.replace('\r\n', '\n').replace('\r', '\n')
    
    # Remove zero-width characters
    text = re.sub(r'[\u200b-\u200d\ufeff]', '', text)
    
    # Split into lines for processing
    lines = text.split('\n')
    normalized_lines = []
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        if not line:
            normalized_lines.append('')
            i += 1
            continue
        
        # Check for hyphenation and line joining
        if i < len(lines) - 1:
            next_line = lines[i + 1].strip()
            
            # Case 1: Line ends with hyphen
            if line.endswith('-') or line.endswith('- '):
                # Remove hyphen and join with next line
                line = line.rstrip('- ').rstrip() + next_line
                i += 2  # Skip next line
            # Case 2: Line ends with short word fragment (likely truncated)
            elif (len(line.split()) > 0 and 
                  len(line.split()[-1]) < 4 and 
                  next_line and 
                  next_line[0].islower()):
                # Join without space
                line = line + next_line
                i += 2  # Skip next line
            # Case 3: Line doesn't end with whitespace and next line starts lowercase
            elif (not line.endswith(' ') and 
                  next_line and 
                  next_line[0].islower() and 
                  not line.endswith('.') and 
                  not line.endswith('!') and 
                  not line.endswith('?')):
                # Join with space
                line = line + ' ' + next_line
                i += 2  # Skip next line
            else:
                i += 1
        else:
            i += 1
        
        normalized_lines.append(line)
    
    # Join lines back
    text = '\n'.join(normalized_lines)
    
    # Normalize bullet points
    bullet_patterns = [
        (r'^[\s]*[-•·▪▫]\s*', '• '),  # Various bullet styles
        (r'^[\s]*\*\s*', '• '),       # Asterisk bullets
        (r'^[\s]*\d+\.\s*', '• '),    # Numbered bullets
    ]
    
    for pattern, replacement in bullet_patterns:
        text = re.sub(pattern, replacement, text, flags=re.MULTILINE)
    
    # Collapse multiple whitespace
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)  # Max 2 consecutive newlines
    
    return text.strip()

def split_into_sections(text: str) -> Dict[str, str]:
    """Split text into sections based on headings"""
    sections = {}
    
    # Enhanced section headers with more variations
    section_patterns = [
        r'^(PROFILE|SUMMARY|OBJECTIVE|ABOUT|PERSONAL SUMMARY|PROFESSIONAL SUMMARY)\s*:?\s*$',
        r'^(EDUCATION|ACADEMIC|QUALIFICATIONS|EDUCATIONAL BACKGROUND)\s*:?\s*$',
        r'^(EXPERIENCE|WORK EXPERIENCE|EMPLOYMENT|PROFESSIONAL EXPERIENCE|CAREER|WORK HISTORY)\s*:?\s*$',
        r'^(SKILLS|TECHNICAL SKILLS|COMPETENCIES|TECHNOLOGIES|TECHNICAL COMPETENCIES|CORE SKILLS|KEY SKILLS|PROGRAMMING SKILLS|SOFTWARE SKILLS|TECHNICAL EXPERTISE)\s*:?\s*$',
        r'^(PROJECTS|PROJECT|PORTFOLIO|KEY PROJECTS|NOTABLE PROJECTS|MAJOR PROJECTS)\s*:?\s*$',
        r'^(CERTIFICATIONS|CERTIFICATES|CREDENTIALS|LICENSES|PROFESSIONAL CERTIFICATIONS)\s*:?\s*$',
        r'^(ACHIEVEMENTS|ACCOMPLISHMENTS|AWARDS|HONORS|RECOGNITION)\s*:?\s*$',
        r'^(LANGUAGES|LANGUAGE SKILLS|SPOKEN LANGUAGES)\s*:?\s*$',
        r'^(INTERESTS|HOBBIES|PERSONAL INTERESTS)\s*:?\s*$',
    ]
    
    lines = text.split('\n')
    current_section = 'header'
    current_content = []
    
    for line in lines:
        line = line.strip()
        if not line:
            if current_content:
                current_content.append('')
            continue
        
        # Check if line is a section header
        is_header = False
        for pattern in section_patterns:
            if re.match(pattern, line, re.IGNORECASE):
                # Save previous section
                if current_content:
                    sections[current_section] = '\n'.join(current_content).strip()
                
                # Start new section
                current_section = line.lower().replace(' ', '_').replace(':', '')
                current_content = []
                is_header = True
                break
        
        if not is_header:
            current_content.append(line)
    
    # Save last section
    if current_content:
        sections[current_section] = '\n'.join(current_content).strip()
    
    # If no sections found, use heuristic segmentation
    if len(sections) <= 1:
        sections = _heuristic_segmentation(text)
    
    return sections

def _heuristic_segmentation(text: str) -> Dict[str, str]:
    """Fallback segmentation when no clear headers are found"""
    sections = {}
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    
    if not paragraphs:
        return sections
    
    # First paragraph as summary
    sections['summary'] = paragraphs[0]
    
    # Enhanced skills detection with more keywords and patterns
    skills_keywords = [
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'go', 'rust', 'php', 'ruby',
        'sql', 'html', 'css', 'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'spring',
        'mysql', 'postgresql', 'mongodb', 'redis', 'aws', 'azure', 'docker', 'kubernetes',
        'tensorflow', 'pytorch', 'pandas', 'numpy', 'git', 'linux', 'tableau', 'excel',
        'agile', 'scrum', 'devops', 'api', 'rest', 'graphql', 'microservices'
    ]
    
    # Look for skills-like patterns
    for i, para in enumerate(paragraphs[1:], 1):
        para_lower = para.lower()
        
        # Check for skills keywords
        skill_count = sum(1 for keyword in skills_keywords if keyword in para_lower)
        
        # Check for skills patterns (comma-separated, bullet points, etc.)
        has_skills_pattern = (
            re.search(r'[,;\n]', para) or  # Comma/semicolon separated
            re.search(r'[•\-\*]', para) or  # Bullet points
            re.search(r'\b(?:proficient|experienced|skilled|expert|advanced|intermediate|beginner)\b', para_lower) or
            re.search(r'\b(?:years?|experience)\s+(?:with|in)\b', para_lower)
        )
        
        # If paragraph has multiple skills or skills patterns, consider it skills section
        if skill_count >= 3 or (skill_count >= 1 and has_skills_pattern):
            sections['skills'] = para
            break
    
    # Remaining paragraphs as experience/education
    remaining = [p for p in paragraphs[1:] if p not in sections.values()]
    if remaining:
        sections['experience'] = '\n\n'.join(remaining)
    
    return sections

def dedupe_sections(sections: Dict[str, str]) -> Dict[str, str]:
    """Remove duplicate content from sections"""
    deduped = {}
    seen_content = set()
    
    for section_name, content in sections.items():
        # Create hash of content for comparison
        content_hash = hash(content.strip())
        
        if content_hash not in seen_content:
            deduped[section_name] = content
            seen_content.add(content_hash)
        else:
            # Content is duplicate, skip or merge
            continue
    
    return deduped

def extract_contact(text: str) -> Tuple[Dict[str, str], float]:
    """Extract contact information with confidence scoring"""
    contact = {"name": "", "email": "", "phone": "", "location": "", "linkedin": None}
    confidence_scores = []
    
    # Extract email
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    email_match = re.search(email_pattern, text)
    if email_match:
        contact["email"] = email_match.group()
        confidence_scores.append(1.0)
    else:
        confidence_scores.append(0.0)
    
    # Extract phone
    phone_patterns = [
        r'\+?(\d{1,4})[\s-]?(\d{6,10})',  # International format
        r'\(?(\d{3})\)?[\s-]?(\d{3})[\s-]?(\d{4})',  # US format
        r'(\d{10})',  # 10 digits
    ]
    
    phone_found = False
    for pattern in phone_patterns:
        phone_match = re.search(pattern, text)
        if phone_match:
            contact["phone"] = phone_match.group()
            phone_found = True
            break
    
    if phone_found:
        confidence_scores.append(1.0)
    else:
        confidence_scores.append(0.0)
    
    # Extract name using spaCy NER if available, otherwise heuristic
    name = _extract_name_enhanced(text)
    contact["name"] = name
    if name:
        confidence_scores.append(0.9)
    else:
        confidence_scores.append(0.0)
    
    # Extract location (simple heuristic)
    location_patterns = [
        r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*([A-Z]{2})\b',  # City, State
        r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*([A-Z][a-z]+)\b',  # City, Country
    ]
    
    location_found = False
    for pattern in location_patterns:
        location_match = re.search(pattern, text)
        if location_match:
            contact["location"] = location_match.group()
            location_found = True
            break
    
    if location_found:
        confidence_scores.append(0.8)
    else:
        confidence_scores.append(0.0)
    
    # Extract LinkedIn
    linkedin_pattern = r'linkedin\.com/in/[\w-]+'
    linkedin_match = re.search(linkedin_pattern, text, re.IGNORECASE)
    if linkedin_match:
        contact["linkedin"] = linkedin_match.group()
        confidence_scores.append(1.0)
    else:
        confidence_scores.append(0.0)
    
    overall_confidence = sum(confidence_scores) / len(confidence_scores)
    return contact, overall_confidence

def _extract_name_enhanced(text: str) -> str:
    """Extract name using enhanced heuristics"""
    lines = text.split('\n')
    
    # Try spaCy NER first
    try:
        import spacy  # type: ignore
        nlp = spacy.load("en_core_web_sm")
        for line in lines[:5]:  # Check first 5 lines
            if line.strip():
                doc = nlp(line.strip())
                for ent in doc.ents:
                    if ent.label_ == "PERSON" and len(ent.text.split()) >= 2:
                        return ent.text
    except ImportError:
        pass
    except Exception:
        pass
    
    # Fallback to heuristic
    for line in lines[:5]:
        line = line.strip()
        if line and len(line.split()) <= 4 and not any(char.isdigit() for char in line):
            if re.match(r'^[A-Za-z\s.-]+$', line) and len(line.split()) >= 2:
                return line
    
    return ""

def extract_skills(skills_text: str) -> Tuple[List[str], float]:
    """Extract skills with enhanced confidence scoring and better detection"""
    if not skills_text:
        return [], 0.0
    
    # Expanded known technical skills for validation
    known_skills = {
        # Programming Languages
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'go', 'rust', 'php', 'ruby', 'swift', 'kotlin',
        'r', 'scala', 'perl', 'bash', 'shell', 'powershell', 'sql', 'html', 'css', 'xml', 'json', 'yaml',
        
        # Frameworks & Libraries
        'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask', 'spring', 'spring boot', 'laravel',
        'symfony', 'rails', 'asp.net', 'jquery', 'bootstrap', 'tailwind', 'sass', 'less', 'webpack', 'babel',
        
        # Databases
        'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'cassandra', 'oracle', 'sqlite', 'mariadb',
        'dynamodb', 'neo4j', 'influxdb', 'couchdb',
        
        # Cloud & DevOps
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins', 'gitlab', 'github', 'bitbucket',
        'ansible', 'chef', 'puppet', 'vagrant', 'nginx', 'apache', 'tomcat', 'iis',
        
        # Data Science & ML
        'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy', 'matplotlib', 'seaborn', 'plotly', 'jupyter',
        'keras', 'opencv', 'spark', 'hadoop', 'kafka', 'airflow', 'dbt', 'mlflow',
        
        # Tools & Software
        'git', 'svn', 'mercurial', 'linux', 'windows', 'macos', 'ubuntu', 'centos', 'debian', 'redhat',
        'tableau', 'power bi', 'excel', 'word', 'powerpoint', 'outlook', 'slack', 'teams', 'zoom',
        'vscode', 'intellij', 'eclipse', 'sublime', 'vim', 'emacs', 'postman', 'insomnia',
        
        # Methodologies & Concepts
        'agile', 'scrum', 'kanban', 'devops', 'ci/cd', 'tdd', 'bdd', 'microservices', 'api', 'rest', 'graphql',
        'soap', 'oauth', 'jwt', 'ssl', 'tls', 'http', 'https', 'tcp', 'ip', 'dns', 'ldap', 'saml',
        
        # Business & Soft Skills
        'project management', 'leadership', 'communication', 'teamwork', 'problem solving', 'analytical thinking',
        'critical thinking', 'time management', 'negotiation', 'presentation', 'mentoring', 'coaching'
    }
    
    # Enhanced skill extraction patterns
    skills = []
    valid_skills = 0
    
    # Method 1: Split by common separators (comma, semicolon, newline, bullet points)
    skill_items = re.split(r'[,;\n\r]|•|[-*]|\|', skills_text)
    
    # Method 2: Also look for skills in bullet point format
    bullet_pattern = r'[•\-\*]\s*([^•\-\*\n]+)'
    bullet_matches = re.findall(bullet_pattern, skills_text, re.IGNORECASE)
    skill_items.extend(bullet_matches)
    
    # Method 3: Look for skills in parentheses or brackets
    paren_pattern = r'\(([^)]+)\)|\[([^\]]+)\]'
    paren_matches = re.findall(paren_pattern, skills_text, re.IGNORECASE)
    for match in paren_matches:
        skill_items.extend([m for m in match if m.strip()])
    
    # Method 4: Look for colon-separated skills (e.g., "Skills: Python, Java, React")
    colon_pattern = r'(?:skills?|technologies?|tools?|languages?)[:\s]+([^:\n]+)'
    colon_matches = re.findall(colon_pattern, skills_text, re.IGNORECASE)
    for match in colon_matches:
        skill_items.extend(re.split(r'[,;\n]', match))
    
    # Method 5: Look for skills mentioned with "using", "with", "experience in"
    context_patterns = [
        r'(?:using|with|experience in|expertise in|proficient in|skilled in)\s+([^.,\n]+)',
        r'(?:built|developed|created|implemented)\s+(?:with|using)\s+([^.,\n]+)',
        r'(?:worked with|familiar with|knowledge of)\s+([^.,\n]+)'
    ]
    for pattern in context_patterns:
        context_matches = re.findall(pattern, skills_text, re.IGNORECASE)
        for match in context_matches:
            skill_items.extend(re.split(r'[,;\n]', match))
    
    for item in skill_items:
        item = item.strip()
        if not item or len(item) < 2 or len(item) > 100:
            continue
            
        # Clean up the item
        item = re.sub(r'^\d+\.?\s*', '', item)  # Remove numbering
        item = re.sub(r'[^\w\s._-]', '', item)  # Remove special chars except common ones
        item = item.strip()
        
        if not item:
            continue
            
        item_lower = item.lower()
        
        # Check if it's a known skill or close match
        if item_lower in known_skills:
            skills.append(item)
            valid_skills += 1
        else:
            # Try fuzzy matching with lower threshold
            import difflib
            matches = difflib.get_close_matches(item_lower, known_skills, n=1, cutoff=0.7)
            if matches:
                skills.append(matches[0])
                valid_skills += 1
            else:
                # Accept if it looks like a skill (more lenient criteria)
                if (re.match(r'^[a-zA-Z0-9\s._-]+$', item) and 
                    len(item.split()) <= 3 and  # Max 3 words
                    not re.match(r'^\d+$', item) and  # Not just numbers
                    not item.lower() in ['and', 'or', 'with', 'using', 'experience', 'years', 'full', 'the', 'a', 'an', 'in', 'at', 'on', 'for', 'to', 'of', 'by', 'from', 'up', 'down', 'out', 'off', 'over', 'under', 'again', 'further', 'then', 'once'] and
                    not item.endswith('.') and  # Not sentences ending with period
                    not item.startswith('and ') and  # Not starting with "and"
                    not item.startswith('or ') and  # Not starting with "or"
                    not item.startswith('with ') and  # Not starting with "with"
                    not item.startswith('using ') and  # Not starting with "using"
                    len(item.strip()) >= 2):  # At least 2 characters
                    skills.append(item)
    
    # Remove duplicates while preserving order
    unique_skills = []
    seen = set()
    for skill in skills:
        skill_lower = skill.lower()
        if skill_lower not in seen:
            unique_skills.append(skill)
            seen.add(skill_lower)
    
    # Calculate confidence based on known skills ratio
    confidence = valid_skills / len(unique_skills) if unique_skills else 0.0
    
    # Boost confidence if we found many skills
    if len(unique_skills) >= 5:
        confidence = min(confidence + 0.2, 1.0)
    
    return unique_skills[:50], confidence  # Increased limit to 50 skills

def extract_education(education_text: str) -> Tuple[List[Dict], float]:
    """Extract education information with confidence scoring"""
    if not education_text:
        return [], 0.0
    
    education = []
    lines = education_text.split('\n')
    confidence_scores = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        edu_item = {
            "degree": "",
            "institution": "",
            "start": "",
            "end": "",
            "score": "",
            "confidence": 0.0
        }
        
        # Extract degree
        degree_patterns = [
            r'(B\.?Tech|B\.?E|B\.?S|B\.?A|M\.?Tech|M\.?S|M\.?A|Ph\.?D|MBA|MCA|B\.?Com|M\.?Com)',
            r'(SSC|HSC|Intermediate|Diploma|Certificate)',
        ]
        
        degree_found = False
        for pattern in degree_patterns:
            degree_match = re.search(pattern, line, re.IGNORECASE)
            if degree_match:
                edu_item["degree"] = degree_match.group()
                degree_found = True
                break
        
        # Extract years
        year_pattern = r'(20\d{2})'
        years = re.findall(year_pattern, line)
        if len(years) >= 1:
            edu_item["start"] = years[0]
        if len(years) >= 2:
            edu_item["end"] = years[1]
        elif len(years) == 1:
            edu_item["end"] = years[0]
        
        # Extract institution (everything except degree and years)
        institution_text = line
        for pattern in degree_patterns:
            institution_text = re.sub(pattern, '', institution_text, flags=re.IGNORECASE)
        institution_text = re.sub(r'20\d{2}', '', institution_text)
        institution_text = re.sub(r'[%CGPA:]+', '', institution_text)
        edu_item["institution"] = institution_text.strip()
        
        # Extract score
        score_patterns = [
            r'(\d+\.?\d*%|\d+\.?\d*/\d+\.?\d*|\d+\.?\d*\s*CGPA)',
        ]
        for pattern in score_patterns:
            score_match = re.search(pattern, line, re.IGNORECASE)
            if score_match:
                edu_item["score"] = score_match.group()
                break
        
        # Calculate confidence
        item_confidence = 0.0
        if degree_found:
            item_confidence += 0.4
        if edu_item["institution"]:
            item_confidence += 0.3
        if edu_item["start"]:
            item_confidence += 0.2
        if edu_item["score"]:
            item_confidence += 0.1
        
        edu_item["confidence"] = item_confidence
        confidence_scores.append(item_confidence)
        
        if item_confidence > 0.3:  # Only include if reasonable confidence
            education.append(edu_item)
    
    overall_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0
    return education, overall_confidence

def extract_experience(experience_text: str) -> Tuple[List[Dict], float]:
    """Extract work experience with confidence scoring"""
    if not experience_text:
        return [], 0.0
    
    experiences = []
    # Split by common separators
    blocks = re.split(r'\n\s*\n|•\s*', experience_text)
    confidence_scores = []
    
    for block in blocks:
        block = block.strip()
        if len(block) < 20:  # Skip very short blocks
            continue
        
        exp_item = {
            "title": "",
            "company": "",
            "start": "",
            "end": "",
            "bullets": [],
            "confidence": 0.0
        }
        
        lines = block.split('\n')
        
        # Extract title (usually first line)
        if lines:
            exp_item["title"] = lines[0].strip()
        
        # Extract company (look for "at" or company patterns)
        company_patterns = [
            r'at\s+([A-Za-z0-9\s&.,-]+)',
            r'@\s*([A-Za-z0-9\s&.,-]+)',
            r'([A-Za-z0-9\s&.,-]+)\s*[-–—]',
        ]
        
        for pattern in company_patterns:
            company_match = re.search(pattern, block, re.IGNORECASE)
            if company_match:
                exp_item["company"] = company_match.group(1).strip()
                break
        
        # Extract dates
        date_patterns = [
            r'(\d{4})\s*[-–—]\s*(\d{4}|Present|Current)',
            r'(\d{4})\s*to\s*(\d{4}|Present|Current)',
        ]
        
        for pattern in date_patterns:
            date_match = re.search(pattern, block, re.IGNORECASE)
            if date_match:
                exp_item["start"] = date_match.group(1)
                exp_item["end"] = date_match.group(2)
                break
        
        # Extract bullets
        bullet_patterns = [
            r'[•·▪▫-]\s*([^\n]+)',
            r'\*\s*([^\n]+)',
            r'\d+\.\s*([^\n]+)',
        ]
        
        for pattern in bullet_patterns:
            bullets = re.findall(pattern, block)
            exp_item["bullets"].extend([bullet.strip() for bullet in bullets])
        
        # Calculate confidence
        item_confidence = 0.0
        if exp_item["title"]:
            item_confidence += 0.3
        if exp_item["company"]:
            item_confidence += 0.3
        if exp_item["start"]:
            item_confidence += 0.2
        if exp_item["bullets"]:
            item_confidence += 0.2
        
        exp_item["confidence"] = item_confidence
        confidence_scores.append(item_confidence)
        
        if item_confidence > 0.3:  # Only include if reasonable confidence
            experiences.append(exp_item)
    
    overall_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0
    return experiences, overall_confidence

def extract_projects(projects_text: str) -> Tuple[List[Dict], float]:
    """Extract project information with confidence scoring"""
    if not projects_text:
        return [], 0.0
    
    projects = []
    # Split by common separators
    blocks = re.split(r'\n\s*\n|•\s*', projects_text)
    confidence_scores = []
    
    for block in blocks:
        block = block.strip()
        if len(block) < 20:  # Skip very short blocks
            continue
        
        project_item = {
            "name": "",
            "description": "",
            "tools": [],
            "confidence": 0.0
        }
        
        lines = block.split('\n')
        
        # First line is usually project name
        if lines:
            project_item["name"] = lines[0].strip()
        
        # Rest is description
        if len(lines) > 1:
            project_item["description"] = '\n'.join(lines[1:]).strip()
        else:
            project_item["description"] = block
        
        # Extract tools/technologies
        tech_keywords = [
            'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node.js',
            'django', 'flask', 'spring', 'sql', 'mongodb', 'aws', 'azure',
            'docker', 'kubernetes', 'tensorflow', 'pytorch', 'pandas', 'numpy'
        ]
        
        block_lower = block.lower()
        for tech in tech_keywords:
            if tech in block_lower:
                project_item["tools"].append(tech)
        
        # Calculate confidence
        item_confidence = 0.0
        if project_item["name"]:
            item_confidence += 0.4
        if project_item["description"]:
            item_confidence += 0.4
        if project_item["tools"]:
            item_confidence += 0.2
        
        project_item["confidence"] = item_confidence
        confidence_scores.append(item_confidence)
        
        if item_confidence > 0.3:  # Only include if reasonable confidence
            projects.append(project_item)
    
    overall_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0
    return projects, overall_confidence

def extract_certifications(cert_text: str) -> Tuple[List[str], float]:
    """Extract certifications with confidence scoring"""
    if not cert_text:
        return [], 0.0
    
    certifications = []
    lines = cert_text.split('\n')
    confidence_scores = []
    
    for line in lines:
        line = line.strip()
        if not line or len(line) < 5:
            continue
        
        # Check if line looks like a certification
        cert_indicators = ['certificate', 'certification', 'coursera', 'udemy', 'edx', 'aws', 'google', 'microsoft']
        line_lower = line.lower()
        
        confidence = 0.0
        if any(indicator in line_lower for indicator in cert_indicators):
            confidence = 0.8
        elif len(line.split()) >= 3:  # Reasonable length
            confidence = 0.6
        
        if confidence > 0.5:
            certifications.append(line)
            confidence_scores.append(confidence)
    
    overall_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0
    return certifications, overall_confidence
