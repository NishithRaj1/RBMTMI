"""
Unit tests for enhanced resume parsing functionality
"""
import pytest
import tempfile
import os
from utils import (
    parse_resume, extract_text_from_file_path, normalize_text, 
    split_into_sections, extract_contact, extract_skills, 
    extract_education, extract_experience, extract_projects, 
    extract_certifications
)

# Sample resume text for testing
SAMPLE_RESUME_TEXT = """
Rathnakaram Nishith Bharadwaj Raju
nishithraj.00@gmail.com | +91 9949159865 | Hyderabad

AI/ML enthusiast and final-year B.Tech Computer Science student with hands-on experience in machine learning, deep learning, and energy optimization using AI models. Passionate about building real-world solutions using NLP, GenAI, and agentic AI architectures. Skilled in developing models, implementing metaheuristic optimization, and deploying interactive AI systems.

EDUCATION
B.Tech Computer Science Engineering
GITAM (Deemed to be University), Hyderabad
2021 - 2025
CGPA: 6.7/10

Intermediate (MPC)
Sri Chaitanya Junior College, Hyderabad
2019 - 2021
94%

SSC
Keshava Reddy School, Manneguda
2018 - 2019
GPA: 10.0

EXPERIENCE
Final Year Project - Energy Optimization
GITAM (Academic Project)
2024 - 2025
• Built forecasting models using LSTM and ARIMA.
• Implemented scheduling with GA, Simulated Annealing, and Harmony Search.
• Deployed prototype using Streamlit with manual and automated input capabilities.
• Adapted model to changing weather, occupancy and energy tariff to achieve cost improvements without IoT sensors.

SKILLS
Python, SQL, TensorFlow, Scikit-learn, NumPy, Pandas, SciPy, Streamlit, LangChain, CrewAI, OpenAI API, Transformers, LSTM, ARIMA, Genetic Algorithm, Simulated Annealing, Harmony Search, Ensemble Learning, Reinforcement Learning, Git, Tableau, Matplotlib

PROJECTS
Optimizing Energy Costs in Smart Buildings using AI
Intelligent energy optimization system that uses machine learning to predict energy consumption and optimize costs in smart buildings. The system combines LSTM and ARIMA models for forecasting with metaheuristic algorithms for scheduling optimization.

CERTIFICATIONS
Python Data Structures - Coursera
Introduction to Java - Coursera
"""

@pytest.fixture
def sample_resume_file():
    """Create a temporary file with sample resume text"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write(SAMPLE_RESUME_TEXT)
        f.flush()
        yield f.name
    os.unlink(f.name)

def test_parse_resume_with_text():
    """Test parsing resume from text"""
    result = parse_resume(resume_text=SAMPLE_RESUME_TEXT)
    
    # Test basic structure
    assert isinstance(result, dict)
    assert 'name' in result
    assert 'contact' in result
    assert 'skills' in result
    assert 'experiences' in result
    assert 'education' in result
    assert 'projects' in result
    assert 'certifications' in result
    assert 'parsing_issues' in result
    
    # Test specific extractions
    assert 'Nishith' in result['name']
    assert result['contact']['email'] == 'nishithraj.00@gmail.com'
    assert '9949159865' in result['contact']['phone']
    assert 'python' in [skill.lower() for skill in result['skills']]
    assert 'tensorflow' in [skill.lower() for skill in result['skills']]
    assert 'langchain' in [skill.lower() for skill in result['skills']]
    
    # Test experiences
    assert len(result['experiences']) > 0
    experience = result['experiences'][0]
    assert 'LSTM' in ' '.join(experience.get('bullets', []))
    assert 'Genetic Algorithm' in ' '.join(experience.get('bullets', []))
    
    # Test parsing issues
    assert 'skills_missing' not in result['parsing_issues']

def test_parse_resume_with_file(sample_resume_file):
    """Test parsing resume from file"""
    result = parse_resume(file_path=sample_resume_file)
    
    assert isinstance(result, dict)
    assert 'Nishith' in result['name']
    assert result['contact']['email'] == 'nishithraj.00@gmail.com'

def test_extract_text_from_file_path(sample_resume_file):
    """Test text extraction from file path"""
    text = extract_text_from_file_path(sample_resume_file)
    
    assert isinstance(text, str)
    assert len(text) > 0
    assert 'Nishith' in text
    assert 'nishithraj.00@gmail.com' in text

def test_normalize_text():
    """Test text normalization and de-hyphenation"""
    raw_text = "This is a test-\nline that should be joined.\n\nAnother paragraph."
    normalized = normalize_text(raw_text)
    
    assert "test-line" in normalized or "testline" in normalized
    assert normalized.count('\n\n') <= 1  # Should not have excessive newlines

def test_split_into_sections():
    """Test section splitting"""
    sections = split_into_sections(SAMPLE_RESUME_TEXT)
    
    assert isinstance(sections, dict)
    assert 'education' in sections
    assert 'experience' in sections
    assert 'skills' in sections
    assert 'projects' in sections
    assert 'certifications' in sections

def test_extract_contact():
    """Test contact information extraction"""
    contact, confidence = extract_contact(SAMPLE_RESUME_TEXT)
    
    assert isinstance(contact, dict)
    assert 'name' in contact
    assert 'email' in contact
    assert 'phone' in contact
    assert 'location' in contact
    
    assert 'Nishith' in contact['name']
    assert contact['email'] == 'nishithraj.00@gmail.com'
    assert '9949159865' in contact['phone']
    assert 'Hyderabad' in contact['location']
    
    assert 0.0 <= confidence <= 1.0

def test_extract_skills():
    """Test skills extraction"""
    skills_section = "Python, SQL, TensorFlow, Scikit-learn, NumPy, Pandas"
    skills, confidence = extract_skills(skills_section)
    
    assert isinstance(skills, list)
    assert 'python' in [skill.lower() for skill in skills]
    assert 'sql' in [skill.lower() for skill in skills]
    assert 'tensorflow' in [skill.lower() for skill in skills]
    
    assert 0.0 <= confidence <= 1.0

def test_extract_education():
    """Test education extraction"""
    education_section = """
    B.Tech Computer Science Engineering
    GITAM (Deemed to be University), Hyderabad
    2021 - 2025
    CGPA: 6.7/10
    """
    education, confidence = extract_education(education_section)
    
    assert isinstance(education, list)
    assert len(education) > 0
    
    edu_item = education[0]
    assert 'B.Tech' in edu_item['degree']
    assert 'GITAM' in edu_item['institution']
    assert edu_item['start'] == '2021'
    assert edu_item['end'] == '2025'
    assert '6.7' in edu_item['score']
    
    assert 0.0 <= confidence <= 1.0

def test_extract_experience():
    """Test experience extraction"""
    experience_section = """
    Final Year Project - Energy Optimization
    GITAM (Academic Project)
    2024 - 2025
    • Built forecasting models using LSTM and ARIMA.
    • Implemented scheduling with GA, Simulated Annealing, and Harmony Search.
    """
    experiences, confidence = extract_experience(experience_section)
    
    assert isinstance(experiences, list)
    assert len(experiences) > 0
    
    exp_item = experiences[0]
    assert 'Energy Optimization' in exp_item['title']
    assert 'GITAM' in exp_item['company']
    assert exp_item['start'] == '2024'
    assert exp_item['end'] == '2025'
    assert len(exp_item['bullets']) > 0
    assert 'LSTM' in ' '.join(exp_item['bullets'])
    
    assert 0.0 <= confidence <= 1.0

def test_extract_projects():
    """Test project extraction"""
    projects_section = """
    Optimizing Energy Costs in Smart Buildings using AI
    Intelligent energy optimization system that uses machine learning to predict energy consumption and optimize costs in smart buildings. The system combines LSTM and ARIMA models for forecasting with metaheuristic algorithms for scheduling optimization.
    """
    projects, confidence = extract_projects(projects_section)
    
    assert isinstance(projects, list)
    assert len(projects) > 0
    
    project = projects[0]
    assert 'Energy Costs' in project['name']
    assert 'machine learning' in project['description'].lower()
    assert 'lstm' in [tool.lower() for tool in project['tools']]
    
    assert 0.0 <= confidence <= 1.0

def test_extract_certifications():
    """Test certification extraction"""
    cert_section = """
    Python Data Structures - Coursera
    Introduction to Java - Coursera
    """
    certifications, confidence = extract_certifications(cert_section)
    
    assert isinstance(certifications, list)
    assert len(certifications) > 0
    assert 'Python Data Structures' in certifications[0]
    assert 'Coursera' in certifications[0]
    
    assert 0.0 <= confidence <= 1.0

def test_parsing_issues_detection():
    """Test that parsing issues are properly detected"""
    # Test with minimal text
    minimal_text = "John Doe"
    result = parse_resume(resume_text=minimal_text)
    
    assert 'parsing_issues' in result
    assert len(result['parsing_issues']) > 0  # Should have several missing fields

def test_confidence_scoring():
    """Test that confidence scores are within valid range"""
    result = parse_resume(resume_text=SAMPLE_RESUME_TEXT)
    
    # Check education confidence
    if result['education']:
        for edu in result['education']:
            assert 0.0 <= edu.get('confidence', 0) <= 1.0
    
    # Check experience confidence
    if result['experiences']:
        for exp in result['experiences']:
            assert 0.0 <= exp.get('confidence', 0) <= 1.0
    
    # Check project confidence
    if result['projects']:
        for project in result['projects']:
            assert 0.0 <= project.get('confidence', 0) <= 1.0

if __name__ == "__main__":
    pytest.main([__file__])
