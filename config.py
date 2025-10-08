"""
Configuration file for the Resume + Mock Test + Mock Interview platform
"""
import os
from dotenv import load_dotenv

# Load environment variables
try:
    load_dotenv()
except Exception as e:
    print(f"Warning: Could not load .env file: {e}")
    print("Using default environment variables or system environment variables.")

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

# Database Configuration
DATABASE_PATH = os.getenv("DATABASE_PATH", "career_platform.db")

# File Upload Configuration
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = ['.pdf', '.docx', '.doc', '.txt']

# Resume Templates
RESUME_TEMPLATES = {
    "professional": "Professional Template",
    "modern": "Modern Template", 
    "creative": "Creative Template",
    "academic": "Academic Template"
}

# ATS Keywords for scoring
ATS_KEYWORDS = [
    "skills", "experience", "education", "certifications", "achievements",
    "projects", "leadership", "teamwork", "communication", "problem solving",
    "analytical", "technical", "management", "innovation", "results"
]

# Mock Test Configuration
TEST_QUESTIONS_COUNT = 10
TEST_TIME_LIMIT = 30  # minutes

# Mock Interview Configuration
INTERVIEW_QUESTIONS_COUNT = 10
INTERVIEW_TIME_PER_QUESTION = 3  # minutes

# Scoring Weights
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
