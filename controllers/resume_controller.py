from flask import request, current_app, render_template
import os
import PyPDF2
import docx2txt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def extract_text_from_pdf(file_path):
    text = ""
    try:
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() or ""
    except Exception as e:
        print(f"Error reading PDF {file_path}: {e}")
    return text


def extract_text_from_docx(file_path):
    try:
        text = docx2txt.process(file_path)
        return text
    except Exception as e:
        print(f"Error reading DOCX {file_path}: {e}")
        return ""


def extract_text_from_txt(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return file.read()


def extract_file(file_path):
    if file_path.endswith(".pdf"):
        return extract_text_from_pdf(file_path)
    elif file_path.endswith(".docx"):
        return extract_text_from_docx(file_path)
    elif file_path.endswith(".txt"):
        return extract_text_from_txt(file_path)
    else:
        return ""


def upload_resume():
    try:
        if 'resumes' not in request.files:
            return render_template('matchResume.html', message='No files uploaded!')

        files = request.files.getlist('resumes')
        job_desc = request.form.get('job_desc')

        if len(files) < 5:
            return render_template('matchResume.html', message='Please enter at least 5 resumes')

        upload_folder = current_app.config.get('uploaded_files', 'uploads/')
        os.makedirs(upload_folder, exist_ok=True)

        resumes = []
        resume_names = []

        # Save files & extract text
        for file in files:
            file_upload = os.path.join(upload_folder, file.filename)
            file.save(file_upload)
            resumes.append(extract_file(file_upload))
            resume_names.append(file.filename)

        if not job_desc or not files:
            return render_template('matchResume.html', message="Please upload both resumes and job description")

        # TF-IDF Matching
        documents = [job_desc] + resumes 
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf_matrix = vectorizer.fit_transform(documents)
        similarity_scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

        # sort top 3 matches
        top_indices = similarity_scores.argsort()[-3:][::-1]
        top_matches = [(resume_names[i], round(similarity_scores[i], 3)) for i in top_indices]

        return render_template('matchResume.html',
                               message='Resumes uploaded successfully!',
                               top_matches=top_matches)

    except Exception as e:
        print(e)
        return render_template('matchResume.html', message="Server error")
