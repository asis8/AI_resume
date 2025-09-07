import streamlit as st
import pdfplumber
import docx
import os
import re
import spacy

st.set_page_config(page_title="AI Resume Analyzer with NLP", layout="centered")
st.title("📄 AI Resume Analyzer with Semantic Matching")

# Load skills from file
def load_skills(file_path):
    if not os.path.exists(file_path):
        return []
    with open(file_path, 'r', encoding='utf-8') as f:
        skills = [line.strip() for line in f.readlines() if line.strip()]
    return skills

# Load job descriptions from file
def load_job_descriptions(file_path):
    if not os.path.exists(file_path):
        return {}
    job_desc = {}
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            if ':' in line:
                title, skills_str = line.split(':', 1)
                skills = [s.strip() for s in skills_str.split(',') if s.strip()]
                job_desc[title.strip()] = skills
    return job_desc

# Extract exact matches
def extract_skills(text, skills_list):
    matched_skills = []
    for skill in skills_list:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text, re.IGNORECASE):
            matched_skills.append(skill)
    return matched_skills

# Semantic matching using spaCy
def extract_skills_nlp(text, skills_list, threshold=0.75):
    doc_text = nlp(text)
    matched_skills = []
    for skill in skills_list:
        doc_skill = nlp(skill)
        similarity = doc_text.similarity(doc_skill)
        if similarity >= threshold:
            matched_skills.append(skill)
    return matched_skills

# Calculate match score
def calculate_score(resume_skills, job_skills):
    matched = set(resume_skills).intersection(set(job_skills))
    score = (len(matched) / len(job_skills)) * 100 if job_skills else 0
    return score, list(matched)

# Load data
skills = load_skills("skills_list.txt")
job_descriptions = load_job_descriptions("job_descriptions.txt")

# Load spaCy model
nlp = spacy.load("en_core_web_md")

# Upload file
uploaded_file = st.file_uploader("Choose a resume file", type=["pdf", "docx"])

if uploaded_file is not None:
    file_details = {
        "filename": uploaded_file.name,
        "filetype": uploaded_file.type,
        "filesize": uploaded_file.size
    }
    st.write(file_details)

    # Extract text
    if uploaded_file.name.endswith(".pdf"):
        with pdfplumber.open(uploaded_file) as pdf:
            text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        st.text_area("Extracted Resume Text", text, height=300)

    elif uploaded_file.name.endswith(".docx"):
        doc = docx.Document(uploaded_file)
        text = "\n".join([para.text for para in doc.paragraphs])
        st.text_area("Extracted Resume Text", text, height=300)

    else:
        st.error("Unsupported file format.")
        st.stop()

    # Extract skills
    exact_matches = extract_skills(text, skills)
    semantic_matches = extract_skills_nlp(text, skills, threshold=0.75)
    all_matches = list(set(exact_matches + semantic_matches))

    if all_matches:
        st.subheader("✅ Skills Found in Resume (Exact + Semantic)")
        for skill in all_matches:
            st.write(f"- {skill}")
    else:
        st.warning("No matching skills found.")

    # Job selection
    job_option = st.selectbox("Select Job Title", list(job_descriptions.keys()))
    required_skills = job_descriptions.get(job_option, [])

    if required_skills:
        st.subheader("📋 Job Requirements")
        st.write(", ".join(required_skills))
    else:
        st.warning("No job description found.")

    # Match and score
    score, matched_skills = calculate_score(all_matches, required_skills)
    st.subheader("📊 Match Results")
    st.write(f"Matched Skills: {', '.join(matched_skills) if matched_skills else 'None'}")
    st.write(f"Match Score: {score:.2f}%")
