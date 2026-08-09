import PyPDF2 as pdf
import re

COMMON_STOPWORDS = {
    'about', 'above', 'after', 'again', 'against', 'all', 'also', 'among', 'any', 'are', 'as', 'at',
    'be', 'because', 'been', 'before', 'being', 'below', 'between', 'both', 'but', 'by', 'can',
    'could', 'did', 'do', 'does', 'doing', 'down', 'during', 'each', 'few', 'for', 'from', 'further',
    'had', 'has', 'have', 'having', 'he', 'her', 'here', 'hers', 'him', 'his', 'how', 'if', 'in',
    'into', 'is', 'it', 'its', 'itself', 'me', 'more', 'most', 'must', 'my', 'myself', 'no', 'nor',
    'not', 'of', 'off', 'on', 'once', 'only', 'or', 'other', 'ought', 'our', 'ours', 'ourselves',
    'out', 'over', 'own', 'same', 'she', 'should', 'so', 'some', 'such', 'than', 'that', 'the',
    'their', 'theirs', 'them', 'themselves', 'then', 'there', 'these', 'they', 'this', 'those',
    'through', 'to', 'too', 'under', 'until', 'up', 'very', 'was', 'we', 'were', 'what', 'when',
    'where', 'which', 'while', 'who', 'whom', 'why', 'will', 'with', 'would', 'you', 'your', 'yours',
    'yourself', 'yourselves'
}

TECHNICAL_SKILLS = [
    'python', 'sql', 'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'rest api', 'api', 'git',
    'javascript', 'java', 'c++', 'c#', 'node', 'react', 'angular', 'django', 'flask', 'spark',
    'hadoop', 'machine learning', 'ml', 'data analysis', 'ci/cd', 'devops', 'linux', 'automation', 'cloud'
]

SOFT_SKILLS = [
    'communication', 'teamwork', 'leadership', 'problem solving', 'adaptability',
    'creative thinking', 'critical thinking', 'collaboration', 'organization', 'time management',
    'customer service', 'presentation', 'conflict resolution'
]

SECTION_KEYWORDS = ['experience', 'education', 'skills', 'projects', 'certifications', 'summary']


def extract_pdf_text(uploaded_file):
    reader = pdf.PdfReader(uploaded_file)
    text = ""
    for page in range(len(reader.pages)):
        page_text = reader.pages[page].extract_text()
        if page_text:
            text += page_text + "\n"
    return text


def extract_docx_text(uploaded_file):
    try:
        import docx
    except ImportError:
        return None

    document = docx.Document(uploaded_file)
    paragraphs = [p.text for p in document.paragraphs if p.text]
    return "\n".join(paragraphs)


def extract_text_from_file(uploaded_file):
    filename = uploaded_file.name.lower()
    if filename.endswith('.pdf'):
        return extract_pdf_text(uploaded_file)
    if filename.endswith('.docx'):
        return extract_docx_text(uploaded_file)
    return None


def normalize_text(text):
    return text.lower().replace('\r', ' ')


def find_keywords(text, keywords):
    text = normalize_text(text)
    found = []
    for keyword in keywords:
        pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
        if re.search(pattern, text):
            found.append(keyword)
    return sorted(found, key=lambda x: keywords.index(x))


def extract_top_keywords(text, max_keywords=8):
    text = normalize_text(text)
    words = re.findall(r"\b[a-z]{4,}\b", text)
    filtered = [word for word in words if word not in COMMON_STOPWORDS]
    unique = list(dict.fromkeys(filtered))
    unique.sort(key=lambda w: (-filtered.count(w), w))
    return unique[:max_keywords]


def compute_resume_completeness(resume_text):
    resume_text = normalize_text(resume_text)
    sections_found = sum(1 for section in SECTION_KEYWORDS if section in resume_text)
    length_score = min(40, len(resume_text) // 25)
    section_score = min(30, sections_found * 8)
    return min(100, 40 + section_score + length_score)


def build_summary(overall_score, missing_tech, missing_soft, sections_found):
    if overall_score >= 80:
        summary = "Your resume is well aligned with the job description and shows strong keyword coverage."
    elif overall_score >= 60:
        summary = "Your resume is a good starting point, but it could better reflect the required skills and sections."
    else:
        summary = "Your resume needs stronger alignment with the job description and more specific skill mentions."

    if missing_tech:
        summary += f" Add or emphasize technical skills: {', '.join(missing_tech)}."
    if missing_soft:
        summary += f" Highlight soft skills such as: {', '.join(missing_soft)}."
    if sections_found < 3:
        summary += " Add clear Experience, Education, and Skills sections for readability."
    return summary


def analyze_resume(resume_text, job_description):
    resume_text = normalize_text(resume_text)
    job_text = normalize_text(job_description)

    resume_tech = find_keywords(resume_text, TECHNICAL_SKILLS)
    resume_soft = find_keywords(resume_text, SOFT_SKILLS)
    job_tech = find_keywords(job_text, TECHNICAL_SKILLS)
    job_soft = find_keywords(job_text, SOFT_SKILLS)

    matched_tech = sorted(set(resume_tech) & set(job_tech), key=lambda x: TECHNICAL_SKILLS.index(x) if x in TECHNICAL_SKILLS else 0)
    matched_soft = sorted(set(resume_soft) & set(job_soft), key=lambda x: SOFT_SKILLS.index(x) if x in SOFT_SKILLS else 0)
    missing_tech = [skill for skill in job_tech if skill not in matched_tech]
    missing_soft = [skill for skill in job_soft if skill not in matched_soft]

    top_keywords = extract_top_keywords(job_text)
    keywords_matched = [keyword for keyword in top_keywords if keyword in resume_text]

    skills_score = int(100 * (len(matched_tech) + len(matched_soft)) / max(1, len(job_tech) + len(job_soft)))
    keyword_score = int(100 * len(keywords_matched) / max(1, len(top_keywords)))
    completeness_score = compute_resume_completeness(resume_text)
    overall_score = int((skills_score * 0.45) + (keyword_score * 0.35) + (completeness_score * 0.20))

    sections_found = sum(1 for section in SECTION_KEYWORDS if section in resume_text)
    summary = build_summary(overall_score, missing_tech, missing_soft, sections_found)

    recommendations = []
    if missing_tech:
        recommendations.append(f"Add or highlight technical skills: {', '.join(missing_tech)}.")
    if missing_soft:
        recommendations.append(f"Highlight soft skills such as: {', '.join(missing_soft)}.")
    if sections_found < 3:
        recommendations.append("Use clear Experience, Education, and Skills sections in your resume.")
    if len(resume_text) < 700:
        recommendations.append("Quantify achievements with metrics and add more detail to your experience bullets.")

    return {
        'resume_tech': resume_tech,
        'resume_soft': resume_soft,
        'job_tech': job_tech,
        'job_soft': job_soft,
        'matched_tech': matched_tech,
        'matched_soft': matched_soft,
        'missing_tech': missing_tech,
        'missing_soft': missing_soft,
        'keywords': top_keywords,
        'keywords_matched': keywords_matched,
        'score_breakdown': {
            'skills': skills_score,
            'keywords': keyword_score,
            'completeness': completeness_score
        },
        'overall_score': overall_score,
        'summary': summary,
        'recommendations': recommendations,
        'sections_found': sections_found
    }
