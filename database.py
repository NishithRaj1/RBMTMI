"""
Database module for local storage using SQLite
"""
import sqlite3
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
from config import DATABASE_PATH

class CareerPlatformDB:
    """Database handler for the career platform"""
    
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.init_database()
    
    def _safe_json_loads(self, json_str, default=None):
        """Safely parse JSON string with fallback to default value"""
        if default is None:
            default = []
        if not json_str or json_str.strip() == '':
            return default
        try:
            return json.loads(json_str)
        except (json.JSONDecodeError, TypeError):
            return default
    
    def init_database(self):
        """Initialize database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create resumes table with enhanced schema
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS resumes (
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
                parsed_struct TEXT,
                embeddings_id TEXT,
                file_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create tests table with enhanced schema
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                resume_id INTEGER,
                jd_id INTEGER,
                test_type TEXT,
                difficulty TEXT,
                questions TEXT,
                user_answers TEXT,
                correct_answers TEXT,
                score REAL,
                feedback TEXT,
                per_question_feedback TEXT,
                improvement_areas TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (resume_id) REFERENCES resumes (id),
                FOREIGN KEY (jd_id) REFERENCES job_descriptions (id)
            )
        ''')
        
        # Create interviews table with enhanced schema
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS interviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                resume_id INTEGER,
                jd_id INTEGER,
                interview_type TEXT,
                questions TEXT,
                user_answers TEXT,
                scores TEXT,
                overall_score REAL,
                feedback TEXT,
                question_results TEXT,
                summary_actionable TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (resume_id) REFERENCES resumes (id),
                FOREIGN KEY (jd_id) REFERENCES job_descriptions (id)
            )
        ''')
        
        # Create job descriptions table with enhanced schema
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS job_descriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                title TEXT,
                company TEXT,
                description TEXT,
                requirements TEXT,
                parsed_keywords TEXT,
                embeddings_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_resume(self, user_id: str, resume_data: Dict) -> int:
        """Save resume to database with enhanced fields"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO resumes (
                user_id, name, email, phone, location, linkedin, summary,
                education, experience, skills, projects, certifications,
                achievements, template, ats_score, parsed_struct, embeddings_id, file_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            resume_data.get('name', ''),
            resume_data.get('email', ''),
            resume_data.get('phone', ''),
            resume_data.get('location', ''),
            resume_data.get('linkedin', ''),
            resume_data.get('summary', ''),
            resume_data.get('education', ''),
            resume_data.get('experience', ''),
            resume_data.get('skills', ''),
            resume_data.get('projects', ''),
            resume_data.get('certifications', ''),
            resume_data.get('achievements', ''),
            resume_data.get('template', ''),
            resume_data.get('ats_score', 0.0),
            json.dumps(resume_data.get('parsed_struct', {})),
            resume_data.get('embeddings_id', ''),
            resume_data.get('file_path', '')
        ))
        
        resume_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return resume_id
    
    def get_resume(self, user_id: str, resume_id: Optional[int] = None) -> Dict:
        """Get resume from database"""
        conn = sqlite3.connect(self.db_path)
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
                'name': result[2],
                'email': result[3],
                'phone': result[4],
                'location': result[5],
                'linkedin': result[6],
                'summary': result[7],
                'education': result[8],
                'experience': result[9],
                'skills': result[10],
                'projects': result[11],
                'certifications': result[12],
                'achievements': result[13],
                'template': result[14],
                'ats_score': result[15],
                'created_at': result[16],
                'updated_at': result[17]
            }
        return {}
    
    def get_user_resumes(self, user_id: str) -> List[Dict]:
        """Get all resumes for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM resumes WHERE user_id = ? ORDER BY created_at DESC
        ''', (user_id,))
        
        results = cursor.fetchall()
        conn.close()
        
        resumes = []
        for result in results:
            resumes.append({
                'id': result[0],
                'user_id': result[1],
                'name': result[2],
                'email': result[3],
                'phone': result[4],
                'location': result[5],
                'linkedin': result[6],
                'summary': result[7],
                'education': result[8],
                'experience': result[9],
                'skills': result[10],
                'projects': result[11],
                'certifications': result[12],
                'achievements': result[13],
                'template': result[14],
                'ats_score': result[15],
                'created_at': result[16],
                'updated_at': result[17]
            })
        
        return resumes
    
    def save_test(self, user_id: str, test_data: Dict) -> int:
        """Save test results to database with enhanced fields"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO tests (
                user_id, resume_id, jd_id, test_type, difficulty, questions, 
                user_answers, correct_answers, score, feedback, per_question_feedback, improvement_areas
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            test_data.get('resume_id'),
            test_data.get('jd_id'),
            test_data.get('test_type', ''),
            test_data.get('difficulty', 'mixed'),
            json.dumps(test_data.get('questions', [])),
            json.dumps(test_data.get('user_answers', [])),
            json.dumps(test_data.get('correct_answers', [])),
            test_data.get('score', 0.0),
            test_data.get('feedback', ''),
            json.dumps(test_data.get('per_question_feedback', [])),
            json.dumps(test_data.get('improvement_areas', []))
        ))
        
        test_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return test_id
    
    def get_test(self, user_id: str, test_id: Optional[int] = None) -> Dict:
        """Get test from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if test_id:
            cursor.execute('''
                SELECT * FROM tests WHERE id = ? AND user_id = ?
            ''', (test_id, user_id))
        else:
            cursor.execute('''
                SELECT * FROM tests WHERE user_id = ? ORDER BY created_at DESC LIMIT 1
            ''', (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'id': result[0],
                'user_id': result[1],
                'resume_id': result[2],
                'jd_id': result[3],
                'test_type': result[4],
                'difficulty': result[5],
                'questions': self._safe_json_loads(result[6]),
                'user_answers': self._safe_json_loads(result[7]),
                'correct_answers': self._safe_json_loads(result[8]),
                'score': result[9],
                'feedback': result[10],
                'per_question_feedback': self._safe_json_loads(result[11]),
                'improvement_areas': self._safe_json_loads(result[12]),
                'created_at': result[13]
            }
        return {}
    
    def save_interview(self, user_id: str, interview_data: Dict) -> int:
        """Save interview results to database with enhanced fields"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO interviews (
                user_id, resume_id, jd_id, interview_type, questions, user_answers, 
                scores, overall_score, feedback, question_results, summary_actionable
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            interview_data.get('resume_id'),
            interview_data.get('jd_id'),
            interview_data.get('interview_type', 'mixed'),
            json.dumps(interview_data.get('questions', [])),
            json.dumps(interview_data.get('user_answers', [])),
            json.dumps(interview_data.get('scores', [])),
            interview_data.get('overall_score', 0.0),
            interview_data.get('feedback', ''),
            json.dumps(interview_data.get('question_results', [])),
            interview_data.get('summary_actionable', '')
        ))
        
        interview_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return interview_id
    
    def get_interview(self, user_id: str, interview_id: Optional[int] = None) -> Dict:
        """Get interview from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if interview_id:
            cursor.execute('''
                SELECT * FROM interviews WHERE id = ? AND user_id = ?
            ''', (interview_id, user_id))
        else:
            cursor.execute('''
                SELECT * FROM interviews WHERE user_id = ? ORDER BY created_at DESC LIMIT 1
            ''', (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'id': result[0],
                'user_id': result[1],
                'questions': self._safe_json_loads(result[2]),
                'user_answers': self._safe_json_loads(result[3]),
                'scores': self._safe_json_loads(result[4]),
                'overall_score': result[5],
                'feedback': result[6],
                'created_at': result[7]
            }
        return {}
    
    def save_job_description(self, user_id: str, jd_data: Dict) -> int:
        """Save job description to database with enhanced fields"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO job_descriptions (
                user_id, title, company, description, requirements, parsed_keywords, embeddings_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            jd_data.get('title', ''),
            jd_data.get('company', ''),
            jd_data.get('description', ''),
            jd_data.get('requirements', ''),
            json.dumps(jd_data.get('parsed_keywords', [])),
            jd_data.get('embeddings_id', '')
        ))
        
        jd_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jd_id
    
    def get_job_description(self, user_id: str, jd_id: Optional[int] = None) -> Dict:
        """Get job description from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if jd_id:
            cursor.execute('''
                SELECT * FROM job_descriptions WHERE id = ? AND user_id = ?
            ''', (jd_id, user_id))
        else:
            cursor.execute('''
                SELECT * FROM job_descriptions WHERE user_id = ? ORDER BY created_at DESC LIMIT 1
            ''', (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'id': result[0],
                'user_id': result[1],
                'title': result[2],
                'company': result[3],
                'description': result[4],
                'requirements': result[5],
                'created_at': result[6]
            }
        return {}
    
    def get_user_history(self, user_id: str) -> Dict:
        """Get user's complete history"""
        return {
            'resumes': self.get_user_resumes(user_id),
            'tests': self.get_user_tests(user_id),
            'interviews': self.get_user_interviews(user_id),
            'job_descriptions': self.get_user_job_descriptions(user_id)
        }
    
    def get_user_tests(self, user_id: str) -> List[Dict]:
        """Get all tests for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM tests WHERE user_id = ? ORDER BY created_at DESC
        ''', (user_id,))
        
        results = cursor.fetchall()
        conn.close()
        
        tests = []
        for result in results:
            tests.append({
                'id': result[0],
                'user_id': result[1],
                'test_type': result[2],
                'questions': self._safe_json_loads(result[3]),
                'user_answers': self._safe_json_loads(result[4]),
                'correct_answers': self._safe_json_loads(result[5]),
                'score': result[6],
                'feedback': result[7],
                'created_at': result[8]
            })
        
        return tests
    
    def get_user_interviews(self, user_id: str) -> List[Dict]:
        """Get all interviews for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM interviews WHERE user_id = ? ORDER BY created_at DESC
        ''', (user_id,))
        
        results = cursor.fetchall()
        conn.close()
        
        interviews = []
        for result in results:
            interviews.append({
                'id': result[0],
                'user_id': result[1],
                'questions': json.loads(result[2]) if result[2] else [],
                'user_answers': json.loads(result[3]) if result[3] else [],
                'scores': json.loads(result[4]) if result[4] else [],
                'overall_score': result[5],
                'feedback': result[6],
                'created_at': result[7]
            })
        
        return interviews
    
    def get_user_job_descriptions(self, user_id: str) -> List[Dict]:
        """Get all job descriptions for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM job_descriptions WHERE user_id = ? ORDER BY created_at DESC
        ''', (user_id,))
        
        results = cursor.fetchall()
        conn.close()
        
        job_descriptions = []
        for result in results:
            job_descriptions.append({
                'id': result[0],
                'user_id': result[1],
                'title': result[2],
                'company': result[3],
                'description': result[4],
                'requirements': result[5],
                'created_at': result[6]
            })
        
        return job_descriptions
    
    def get_resume_by_id(self, resume_id: int) -> Dict:
        """Get resume by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM resumes WHERE id = ?
        ''', (resume_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'id': result[0],
                'user_id': result[1],
                'name': result[2],
                'email': result[3],
                'phone': result[4],
                'location': result[5],
                'linkedin': result[6],
                'summary': result[7],
                'education': result[8],
                'experience': result[9],
                'skills': result[10],
                'projects': result[11],
                'certifications': result[12],
                'achievements': result[13],
                'template': result[14],
                'ats_score': result[15],
                'parsed_struct': json.loads(result[16]) if result[16] else {},
                'embeddings_id': result[17],
                'file_path': result[18],
                'created_at': result[19],
                'updated_at': result[20]
            }
        return {}
    
    def get_jd_by_id(self, jd_id: int) -> Dict:
        """Get job description by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM job_descriptions WHERE id = ?
        ''', (jd_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'id': result[0],
                'user_id': result[1],
                'title': result[2],
                'company': result[3],
                'description': result[4],
                'requirements': result[5],
                'parsed_keywords': json.loads(result[6]) if result[6] else [],
                'embeddings_id': result[7],
                'created_at': result[8]
            }
        return {}
    
    def update_resume_embeddings(self, resume_id: int, embeddings_id: str):
        """Update resume with embeddings ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE resumes SET embeddings_id = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (embeddings_id, resume_id))
        
        conn.commit()
        conn.close()
    
    def update_jd_embeddings(self, jd_id: int, embeddings_id: str):
        """Update job description with embeddings ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE job_descriptions SET embeddings_id = ?
            WHERE id = ?
        ''', (embeddings_id, jd_id))
        
        conn.commit()
        conn.close()
    
    def get_latest_resume(self, user_id: str) -> Dict:
        """Get user's latest resume"""
        return self.get_resume(user_id)
    
    def get_latest_jd(self, user_id: str) -> Dict:
        """Get user's latest job description"""
        return self.get_job_description(user_id)
    
    
    def get_interview(self, user_id: str, interview_id: int) -> Dict:
        """Get interview by ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM interviews 
                WHERE user_id = ? AND id = ?
            """, (user_id, interview_id))
            result = cursor.fetchone()
            conn.close()
            
            if result:
                columns = [description[0] for description in cursor.description]
                interview = dict(zip(columns, result))
                
                # Parse JSON fields safely
                interview['questions'] = self._safe_json_loads(interview.get('questions', '[]'))
                interview['user_answers'] = self._safe_json_loads(interview.get('user_answers', '[]'))
                interview['scores'] = self._safe_json_loads(interview.get('scores', '[]'))
                interview['question_results'] = self._safe_json_loads(interview.get('question_results', '[]'))
                interview['context'] = self._safe_json_loads(interview.get('context', '{}'), default={})
                
                return interview
            return {}
        except Exception as e:
            print(f"Error getting interview: {e}")
            return {}
    
    def update_interview(self, user_id: str, interview_id: int, interview_data: Dict):
        """Update interview data"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE interviews SET
                    user_answers = ?,
                    scores = ?,
                    overall_score = ?,
                    feedback = ?,
                    question_results = ?,
                    summary_actionable = ?,
                    updated_at = ?
                WHERE user_id = ? AND id = ?
            """, (
                json.dumps(interview_data.get('user_answers', [])),
                json.dumps(interview_data.get('scores', [])),
                interview_data.get('overall_score', 0.0),
                interview_data.get('feedback', ''),
                json.dumps(interview_data.get('question_results', [])),
                interview_data.get('summary_actionable', ''),
                datetime.now().isoformat(),
                user_id,
                interview_id
            ))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error updating interview: {e}")
    
    def get_user_interviews(self, user_id: str) -> List[Dict]:
        """Get all interviews for a user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM interviews 
                WHERE user_id = ? 
                ORDER BY created_at DESC
            """, (user_id,))
            results = cursor.fetchall()
            conn.close()
            
            interviews = []
            for result in results:
                columns = [description[0] for description in cursor.description]
                interview = dict(zip(columns, result))
                
                # Parse JSON fields safely
                interview['questions'] = self._safe_json_loads(interview.get('questions', '[]'))
                interview['user_answers'] = self._safe_json_loads(interview.get('user_answers', '[]'))
                interview['scores'] = self._safe_json_loads(interview.get('scores', '[]'))
                interview['question_results'] = self._safe_json_loads(interview.get('question_results', '[]'))
                interview['context'] = self._safe_json_loads(interview.get('context', '{}'), default={})
                
                interviews.append(interview)
            
            return interviews
        except Exception as e:
            print(f"Error getting user interviews: {e}")
            return []
