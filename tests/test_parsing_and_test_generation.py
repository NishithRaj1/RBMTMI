"""
Test file for parsing and test generation functionality
"""
import unittest
import sys
import os
import json

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils import parse_resume, get_embeddings, calculate_similarity
from mock_test import generate_mock_test, grade_mock_test
from optimize_resume_jd import optimize_resume_for_jd

class TestResumeParsing(unittest.TestCase):
    """Test resume parsing functionality"""
    
    def setUp(self):
        """Set up test data"""
        self.sample_resume_text = """
        John Doe
        john.doe@email.com | (555) 123-4567 | New York, NY
        https://linkedin.com/in/johndoe
        
        PROFESSIONAL SUMMARY
        Experienced software engineer with 5+ years of experience in Python, JavaScript, and cloud technologies.
        
        EDUCATION
        Bachelor of Science in Computer Science
        University of Technology, 2018
        GPA: 3.8/4.0
        
        EXPERIENCE
        Senior Software Engineer - TechCorp (2020-2023)
        • Developed web applications using Python and React
        • Led team of 3 developers
        • Improved system performance by 40%
        
        Software Engineer - StartupXYZ (2018-2020)
        • Built REST APIs using Django
        • Implemented CI/CD pipelines
        • Collaborated with cross-functional teams
        
        SKILLS
        Python, JavaScript, React, Node.js, SQL, Git, AWS, Docker
        
        PROJECTS
        E-commerce Platform (2022)
        • Built full-stack application using React and Node.js
        • Implemented payment integration with Stripe
        
        CERTIFICATIONS
        AWS Certified Solutions Architect (2023)
        Google Analytics Certified (2022)
        """
    
    def test_parse_resume_basic(self):
        """Test basic resume parsing"""
        result = parse_resume(resume_text=self.sample_resume_text)
        
        # Check that required fields are present
        self.assertIn('name', result)
        self.assertIn('contact', result)
        self.assertIn('summary', result)
        self.assertIn('experiences', result)
        self.assertIn('education', result)
        self.assertIn('skills', result)
        
        # Check specific parsing results
        self.assertEqual(result['name'], 'John Doe')
        self.assertEqual(result['contact']['email'], 'john.doe@email.com')
        self.assertEqual(result['contact']['phone'], '(555) 123-4567')
        self.assertGreater(len(result['experiences']), 0)
        self.assertGreater(len(result['skills']), 0)
    
    def test_parse_resume_contact_extraction(self):
        """Test contact information extraction"""
        result = parse_resume(resume_text=self.sample_resume_text)
        
        # Test email extraction
        self.assertEqual(result['contact']['email'], 'john.doe@email.com')
        
        # Test phone extraction
        self.assertEqual(result['contact']['phone'], '(555) 123-4567')
    
    def test_parse_resume_experience_extraction(self):
        """Test work experience extraction"""
        result = parse_resume(resume_text=self.sample_resume_text)
        
        experiences = result['experiences']
        self.assertGreater(len(experiences), 0)
        
        # Check first experience
        first_exp = experiences[0]
        self.assertIn('title', first_exp)
        self.assertIn('company', first_exp)
        self.assertIn('bullets', first_exp)
        
        # Check that bullets are extracted
        self.assertGreater(len(first_exp['bullets']), 0)
    
    def test_parse_resume_skills_extraction(self):
        """Test skills extraction"""
        result = parse_resume(resume_text=self.sample_resume_text)
        
        skills = result['skills']
        self.assertGreater(len(skills), 0)
        
        # Check that common skills are found
        skill_text = ' '.join(skills).lower()
        self.assertIn('python', skill_text)
        self.assertIn('javascript', skill_text)
        self.assertIn('react', skill_text)
    
    def test_parse_resume_parsing_issues(self):
        """Test parsing issues detection"""
        # Test with minimal text
        minimal_text = "John Doe\njohn@email.com"
        result = parse_resume(resume_text=minimal_text)
        
        # Should detect parsing issues
        self.assertIn('parsing_issues', result)
        self.assertGreater(len(result['parsing_issues']), 0)

class TestEmbeddings(unittest.TestCase):
    """Test embeddings functionality"""
    
    def test_get_embeddings(self):
        """Test getting embeddings for text"""
        text = "This is a test sentence for embeddings."
        
        # Note: This test requires OpenAI API key
        # Skip if no API key available
        if not os.getenv('OPENAI_API_KEY'):
            self.skipTest("OpenAI API key not available")
        
        embedding = get_embeddings(text)
        
        # Check that embedding is returned
        self.assertIsInstance(embedding, list)
        self.assertGreater(len(embedding), 0)
        self.assertIsInstance(embedding[0], float)
    
    def test_calculate_similarity(self):
        """Test similarity calculation between embeddings"""
        # Test with identical embeddings
        embedding1 = [1.0, 2.0, 3.0, 4.0]
        embedding2 = [1.0, 2.0, 3.0, 4.0]
        
        similarity = calculate_similarity(embedding1, embedding2)
        self.assertAlmostEqual(similarity, 1.0, places=5)
        
        # Test with orthogonal embeddings
        embedding3 = [1.0, 0.0, 0.0, 0.0]
        embedding4 = [0.0, 1.0, 0.0, 0.0]
        
        similarity = calculate_similarity(embedding3, embedding4)
        self.assertAlmostEqual(similarity, 0.0, places=5)
        
        # Test with empty embeddings
        similarity = calculate_similarity([], [])
        self.assertEqual(similarity, 0.0)

class TestMockTestGeneration(unittest.TestCase):
    """Test mock test generation functionality"""
    
    def setUp(self):
        """Set up test data"""
        self.sample_resume_struct = {
            'name': 'John Doe',
            'contact': {'email': 'john@email.com', 'phone': '555-1234'},
            'summary': 'Experienced software engineer',
            'experiences': [
                {
                    'title': 'Software Engineer',
                    'company': 'TechCorp',
                    'start': '2020',
                    'end': '2023',
                    'bullets': ['Developed web applications', 'Led team of developers']
                }
            ],
            'education': [
                {
                    'degree': 'Bachelor of Science in Computer Science',
                    'institution': 'University of Technology',
                    'year': '2018'
                }
            ],
            'skills': ['Python', 'JavaScript', 'React', 'SQL'],
            'projects': [],
            'certifications': []
        }
        
        self.sample_jd_text = """
        Software Engineer Position
        We are looking for a software engineer with experience in Python, JavaScript, and web development.
        Requirements:
        - 3+ years of experience in software development
        - Proficiency in Python and JavaScript
        - Experience with React and SQL
        - Strong problem-solving skills
        """
    
    def test_generate_mock_test_basic(self):
        """Test basic mock test generation"""
        # Note: This test requires OpenAI API key
        if not os.getenv('OPENAI_API_KEY'):
            self.skipTest("OpenAI API key not available")
        
        test_id = generate_mock_test(
            resume_struct=self.sample_resume_struct,
            jd_text=self.sample_jd_text,
            num_questions=5,
            difficulty='medium'
        )
        
        # Check that test ID is returned
        self.assertIsNotNone(test_id)
        self.assertIsInstance(test_id, int)
    
    def test_generate_mock_test_without_resume(self):
        """Test mock test generation with only JD"""
        if not os.getenv('OPENAI_API_KEY'):
            self.skipTest("OpenAI API key not available")
        
        test_id = generate_mock_test(
            resume_struct=None,
            jd_text=self.sample_jd_text,
            num_questions=3,
            difficulty='easy'
        )
        
        self.assertIsNotNone(test_id)
        self.assertIsInstance(test_id, int)
    
    def test_grade_mock_test(self):
        """Test mock test grading"""
        if not os.getenv('OPENAI_API_KEY'):
            self.skipTest("OpenAI API key not available")
        
        # First generate a test
        test_id = generate_mock_test(
            resume_struct=self.sample_resume_struct,
            jd_text=self.sample_jd_text,
            num_questions=3,
            difficulty='easy'
        )
        
        if test_id is None:
            self.skipTest("Could not generate test")
        
        # Grade the test with sample answers
        user_answers = ['A', 'B', 'C']
        result = grade_mock_test(test_id, user_answers)
        
        # Check that grading result is returned
        self.assertIn('score', result)
        self.assertIn('per_question_feedback', result)
        self.assertIn('overall_feedback', result)
        self.assertIn('improvement_areas', result)
        
        # Check score is a number
        self.assertIsInstance(result['score'], (int, float))
        self.assertGreaterEqual(result['score'], 0)
        self.assertLessEqual(result['score'], 100)

class TestResumeOptimization(unittest.TestCase):
    """Test resume optimization functionality"""
    
    def setUp(self):
        """Set up test data"""
        self.sample_resume_text = """
        John Doe
        john.doe@email.com | (555) 123-4567
        
        PROFESSIONAL SUMMARY
        Software engineer with experience in web development.
        
        EXPERIENCE
        Software Engineer - TechCorp (2020-2023)
        • Developed web applications
        • Worked with Python and JavaScript
        
        SKILLS
        Python, JavaScript, HTML, CSS
        """
        
        self.sample_jd_text = """
        Senior Software Engineer
        We are looking for a senior software engineer with expertise in Python, JavaScript, React, and cloud technologies.
        Requirements:
        - 5+ years of experience
        - Strong Python and JavaScript skills
        - Experience with React and Node.js
        - Cloud platform experience (AWS, Azure)
        - Database design and optimization
        """
        
        self.optimization_options = {
            'optimize_keywords': True,
            'optimize_format': True,
            'add_quantifiable': True,
            'optimize_summary': True,
            'optimize_skills': True,
            'add_missing_skills': True,
            'custom_instructions': 'Focus on cloud technologies and database skills'
        }
    
    def test_optimize_resume_for_jd(self):
        """Test resume optimization for job description"""
        if not os.getenv('OPENAI_API_KEY'):
            self.skipTest("OpenAI API key not available")
        
        result = optimize_resume_for_jd(
            resume_text=self.sample_resume_text,
            jd_text=self.sample_jd_text,
            optimization_options=self.optimization_options
        )
        
        # Check that optimization result is returned
        self.assertIn('resume_id', result)
        self.assertIn('jd_id', result)
        self.assertIn('parsed_resume_struct', result)
        self.assertIn('embeddings_id', result)
        self.assertIn('ats_score', result)
        self.assertIn('optimized_resume', result)
        self.assertIn('scores', result)
        
        # Check that IDs are returned
        self.assertIsInstance(result['resume_id'], int)
        self.assertIsInstance(result['jd_id'], int)
        
        # Check that optimized resume is longer than original
        self.assertGreater(len(result['optimized_resume']), len(self.sample_resume_text))

class TestIntegration(unittest.TestCase):
    """Test integration between modules"""
    
    def test_end_to_end_workflow(self):
        """Test complete workflow from resume parsing to test generation"""
        if not os.getenv('OPENAI_API_KEY'):
            self.skipTest("OpenAI API key not available")
        
        # Step 1: Parse resume
        sample_resume = """
        Jane Smith
        jane.smith@email.com | (555) 987-6543
        
        PROFESSIONAL SUMMARY
        Data scientist with expertise in machine learning and Python.
        
        EXPERIENCE
        Data Scientist - DataCorp (2021-2023)
        • Built ML models using Python and scikit-learn
        • Analyzed large datasets using pandas and numpy
        • Created data visualizations with matplotlib
        
        SKILLS
        Python, Machine Learning, Pandas, NumPy, Scikit-learn, SQL
        """
        
        parsed_resume = parse_resume(resume_text=sample_resume)
        self.assertIsNotNone(parsed_resume)
        self.assertIn('name', parsed_resume)
        
        # Step 2: Generate test based on parsed resume
        test_id = generate_mock_test(
            resume_struct=parsed_resume,
            jd_text="Data Scientist position requiring Python and ML skills",
            num_questions=3,
            difficulty='medium'
        )
        
        self.assertIsNotNone(test_id)
        
        # Step 3: Grade the test
        user_answers = ['A', 'B', 'A']
        grading_result = grade_mock_test(test_id, user_answers)
        
        self.assertIsNotNone(grading_result)
        self.assertIn('score', grading_result)

if __name__ == '__main__':
    # Create tests directory if it doesn't exist
    os.makedirs('tests', exist_ok=True)
    
    # Run tests
    unittest.main(verbosity=2)
