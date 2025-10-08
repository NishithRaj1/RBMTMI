# 🚀 Career Preparation Platform

A comprehensive **Resume + Mock Test + Mock Interview platform** built with **Streamlit**, **LangChain**, and **OpenAI API**. This platform helps users create ATS-friendly resumes, take mock tests, and practice interviews with AI-powered feedback.

## ✨ Features

### 📝 Resume Builder
- **Create New Resume**: AI-powered resume generation from form input
- **Upload & Update**: Improve existing resumes with AI assistance
- **Optimize for Job Description**: Tailor resumes for specific job postings
- **ATS Score Calculation**: Get compatibility scores for automated tracking systems
- **Multiple Templates**: Professional, Modern, Creative, and Academic templates

### 📝 Mock Tests
- **Customized Questions**: Generate tests based on resume or job description
- **Multiple Question Types**: Technical, Behavioral, Industry-specific, and Mixed
- **Difficulty Levels**: Beginner, Intermediate, Advanced, and Mixed
- **Detailed Feedback**: Get explanations and improvement suggestions
- **Performance Tracking**: Track scores and progress over time

### 🎤 Mock Interviews
- **AI-Generated Questions**: Personalized questions based on your background
- **Interview Types**: Technical, Behavioral, General, and Mixed interviews
- **Hints & Tips**: Get guidance on how to answer each question
- **Voice Support**: Text-based interviews (voice coming soon)
- **Comprehensive Feedback**: Detailed evaluation and improvement areas

### 📊 Progress Tracking
- **Performance Analytics**: Track improvement over time
- **Score History**: View past test and interview scores
- **Resume Versions**: Manage multiple resume versions
- **Detailed Reports**: Get insights into strengths and weaknesses

## 🛠️ Technology Stack

- **Frontend**: Streamlit
- **AI/LLM**: LangChain + OpenAI GPT API
- **Database**: SQLite (local storage)
- **File Processing**: PyPDF2, python-docx
- **Audio Processing**: pydub, speech-recognition (for future voice features)

## 🚀 Quick Start & Installation

### Prerequisites
- Python 3.8 or higher
- OpenAI API key (get from https://platform.openai.com/api-keys)
- Git (optional, for cloning)

### 1. Setup Project

```bash
# Navigate to your project directory
cd C:\Users\nishi\OneDrive\Desktop\resc

# Activate virtual environment (if not already activated)
venv\Scripts\activate

# Install all required dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file in your project root:

```bash
# Copy the example environment file
copy env_example.txt .env
```

Edit the `.env` file and add your OpenAI API key:
```env
OPENAI_API_KEY=your_actual_openai_api_key_here
OPENAI_MODEL=gpt-3.5-turbo
DATABASE_PATH=career_platform.db
```

**⚠️ Important**: Replace `your_actual_openai_api_key_here` with your real OpenAI API key from https://platform.openai.com/api-keys

### 3. Run the Application

```bash
# Make sure you're in the project directory and virtual environment is activated
streamlit run app.py
```

The application will automatically open in your browser at `http://localhost:8501`

### 4. Alternative Run Commands

```bash
# Run on a different port (e.g., 8502)
streamlit run app.py --server.port 8502

# Run with debug mode
streamlit run app.py --logger.level debug

# Run with custom server address
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

## 📋 Complete Setup Commands (One-Time Setup)

If you're setting up the project for the first time, run these commands in order:

```bash
# 1. Navigate to project directory
cd C:\Users\nishi\OneDrive\Desktop\resc

# 2. Activate virtual environment
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create environment file
copy env_example.txt .env

# 5. Edit .env file and add your OpenAI API key
# (Open .env in your text editor and replace the placeholder)

# 6. Run the application
streamlit run app.py
```

## 🔧 Troubleshooting

### Common Issues and Solutions

#### 1. Virtual Environment Issues
```bash
# If virtual environment is not activated
venv\Scripts\activate

# If virtual environment doesn't exist, create one
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

#### 2. Dependency Issues
```bash
# Check installed packages
pip list

# Reinstall requirements
pip install -r requirements.txt --force-reinstall

# Upgrade pip if needed
python -m pip install --upgrade pip
```

#### 3. API Key Issues
```bash
# Check if .env file exists
type .env

# Verify API key is set correctly
echo %OPENAI_API_KEY%
```

#### 4. Port Already in Use
```bash
# Run on different port
streamlit run app.py --server.port 8502

# Or kill process using port 8501
netstat -ano | findstr :8501
taskkill /PID <PID_NUMBER> /F
```

#### 5. Database Issues
```bash
# Delete database file to reset (WARNING: This will delete all data)
del career_platform.db

# The database will be recreated automatically on next run
```

### Debug Commands

```bash
# Run with verbose logging
streamlit run app.py --logger.level debug

# Check Streamlit version
streamlit --version

# Check Python version
python --version

# Check if all imports work
python -c "import streamlit, langchain, openai; print('All imports successful')"
```

## 📁 Project Structure

```
resc/
├── app.py                      # Main Streamlit application
├── config.py                   # Configuration settings
├── utils.py                    # Utility functions
├── database.py                 # Database operations
├── create_resume.py           # Resume creation module
├── upload_update_resume.py    # Resume upload/update module
├── optimize_resume_jd.py      # Resume optimization module
├── mock_test.py               # Mock test module
├── mock_interview.py          # Mock interview module
├── requirements.txt           # Python dependencies
├── env_example.txt            # Environment variables template
├── career_platform.db         # SQLite database (auto-created)
├── venv/                      # Virtual environment
├── README.md                  # This file
└── .env                       # Environment variables (create this)
```

## 🎯 Usage Guide

### Creating a Resume

1. **Navigate to Resume Builder**
2. **Choose an option**:
   - **Create New**: Fill out the form and let AI generate your resume
   - **Upload & Update**: Upload existing resume and improve it
   - **Optimize for JD**: Upload resume + job description for targeted optimization
3. **Review and download** your ATS-optimized resume

### Taking Mock Tests

1. **Navigate to Mock Test**
2. **Select test source**: Use existing resume, upload files, or enter text manually
3. **Configure test**: Choose type, difficulty, number of questions, and time limit
4. **Take the test** and get detailed feedback
5. **Review results** and improvement suggestions

### Mock Interviews

1. **Navigate to Mock Interview**
2. **Select interview source**: Resume, job description, or both
3. **Configure interview**: Choose type, difficulty, and focus areas
4. **Answer questions** with hints and tips available
5. **Get comprehensive feedback** on your performance

### Tracking Progress

1. **Navigate to My Progress**
2. **View statistics**: Resumes, tests, interviews completed
3. **Analyze trends**: Performance over time
4. **Review feedback**: Detailed insights and recommendations

## 🔧 Configuration

### Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `OPENAI_MODEL`: GPT model to use (default: gpt-3.5-turbo)
- `DATABASE_PATH`: SQLite database path (default: career_platform.db)

### Customization

You can customize the platform by modifying:

- **Templates**: Add new resume templates in `config.py`
- **Scoring Weights**: Adjust ATS scoring criteria in `config.py`
- **Question Types**: Modify test and interview question categories
- **UI Styling**: Update CSS in `app.py`

## 📊 Database Schema

The platform uses SQLite with the following tables:

- **resumes**: Store resume data and ATS scores
- **tests**: Store test questions, answers, and scores
- **interviews**: Store interview questions, answers, and feedback
- **job_descriptions**: Store job description data

## 🚀 Daily Usage Commands

### Quick Start (Every Time You Use the App)

```bash
# 1. Navigate to project directory
cd C:\Users\nishi\OneDrive\Desktop\resc

# 2. Activate virtual environment
venv\Scripts\activate

# 3. Run the application
streamlit run app.py
```

### Stop the Application

- Press `Ctrl + C` in the terminal to stop the Streamlit server
- Or close the terminal window

### Restart the Application

```bash
# If the app is already running, stop it first (Ctrl + C)
# Then run again
streamlit run app.py
```

## 🔍 Development Commands

### For Developers

```bash
# Install development dependencies
pip install -r requirements.txt

# Run with auto-reload (for development)
streamlit run app.py --server.runOnSave true

# Run with custom configuration
streamlit run app.py --server.port 8502 --server.address 0.0.0.0

# Check application logs
streamlit run app.py --logger.level debug
```

### Database Management

```bash
# Reset database (WARNING: Deletes all data)
del career_platform.db

# Backup database
copy career_platform.db career_platform_backup.db

# Check database file
dir career_platform.db
```

## 🚧 Future Enhancements

- **Voice-based Interviews**: Real-time speech recognition and evaluation
- **Advanced Analytics**: More detailed performance insights
- **Resume Templates**: Additional professional templates
- **Export Options**: PDF, Word, and other format exports
- **Collaboration**: Share resumes and get feedback from others
- **Integration**: Connect with job boards and ATS systems

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support & FAQ

### Common Questions

**Q: The app won't start, what should I do?**
A: Check if your virtual environment is activated and all dependencies are installed. Run `pip install -r requirements.txt` to ensure all packages are up to date.

**Q: I'm getting an API key error, what's wrong?**
A: Make sure you've created a `.env` file with your actual OpenAI API key. The key should start with `sk-` and be from https://platform.openai.com/api-keys

**Q: Can I use this without an OpenAI API key?**
A: No, the AI features require an OpenAI API key. You can get one from https://platform.openai.com/api-keys

**Q: How much will the OpenAI API cost?**
A: The cost depends on usage. GPT-3.5-turbo is very affordable (around $0.002 per 1K tokens). A typical resume generation costs less than $0.01.

**Q: Is my data secure?**
A: Yes, all data is stored locally in your SQLite database. No personal information is sent to external servers except for OpenAI API calls.

### Getting Help

If you encounter any issues:

1. Check the console for error messages
2. Verify your OpenAI API key is correct
3. Ensure all dependencies are installed
4. Check the database file permissions
5. Try running with debug mode: `streamlit run app.py --logger.level debug`

## 🙏 Acknowledgments

- **OpenAI** for providing the GPT API
- **LangChain** for LLM orchestration
- **Streamlit** for the web framework
- **Community** for feedback and suggestions

---

**Built with ❤️ for career success!**

## 📞 Quick Reference

| Command | Purpose |
|---------|---------|
| `venv\Scripts\activate` | Activate virtual environment |
| `streamlit run app.py` | Start the application |
| `pip install -r requirements.txt` | Install dependencies |
| `copy env_example.txt .env` | Create environment file |
| `Ctrl + C` | Stop the application |
