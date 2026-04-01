# Resume Analysis and Job Matching System

## Overview

The **Resume Analysis and Job Matching System** is an AI-powered recruitment automation platform designed to streamline the resume screening process. The system analyzes candidate resumes, extracts relevant information such as skills and work experience, and compares them with job descriptions to determine candidate suitability.

To handle resumes with complex layouts, the system applies **DBSCAN clustering** to group text blocks based on their spatial coordinates. This enables the correct reconstruction of resume sections even in **multi-column layouts**.

The backend is built using **FastAPI**, leveraging **asynchronous processing with asyncio and FastAPI concurrency** to efficiently handle **bulk resume uploads**.

Candidate resumes are stored in **MongoDB using PyMongo**, allowing efficient storage and retrieval of resume data and analysis results.

Additionally, the system integrates with the **Groq API** to automatically generate **three tailored interview questions** for each candidate based on their resume and job requirements.

---

# Objectives

* Automate resume screening and candidate evaluation
* Extract structured information from unstructured resumes
* Detect and process multi-column resume layouts
* Match candidate resumes with job descriptions
* Generate candidate compatibility scores
* Automatically generate interview questions
* Efficiently process large volumes of resumes

---

# Project Structure

resume-screening-app/

│
├── templates/
│   ├── index.html
│
├── UploadFolder/
├
├── Assets/
│   ├── image-1.png
│   ├── image.png
│
├── app.py
├── DB_insertor.py
├── detector.py
├── requirements.txt
└── README.md

# Key Features

## Resume Parsing

The system accepts resumes in **PDF format** and extracts the raw text content along with positional information of text blocks.

---

## Layout Detection using DBSCAN

Resumes frequently contain **multiple columns or irregular layouts**, which can disrupt traditional text extraction.

To solve this problem, the system uses **DBSCAN (Density-Based Spatial Clustering of Applications with Noise)** to cluster text blocks based on their **x and y coordinates**.

Benefits of DBSCAN in this system:

* Does not require specifying the number of clusters
* Handles irregular resume structures
* Groups related text blocks together
* Identifies noise and outliers in layout

This enables accurate reconstruction of resume sections.

---

## Experience Extraction using Regex

Candidate work experience is extracted using **regular expression pattern matching**.

Regex patterns are used to identify:

* Date ranges
* Employment durations

Example patterns include detection of formats such as:

```
2020 - Present
2019 - 2023
Mar 2021 - May 2025
```

This allows the system to estimate candidate experience even from **unstructured resume text**.

---

## Skill Extraction

The system identifies skills present in the resume and compares them against job requirements to compute a **skill match score**.

---

## Resume–Job Description Matching

Text similarity techniques compare resume content with the job description to determine candidate suitability.

---

## Candidate Scoring

The final candidate score is based on multiple factors:

* Skill match score
* Resume-job similarity
* Experience matching

---

## Interview Question Generation (Groq API)

The system integrates with the **Groq API** to generate **three interview questions tailored to the candidate’s resume**.

The AI analyzes:

* Missing Skills
* Resume
* Job Description

```

This assists recruiters in preparing relevant interview questions quickly.

---

## FastAPI Backend with Concurrency

The system backend is implemented using **FastAPI**, which provides high-performance API handling.

The application utilizes:

* **FastAPI concurrency**
* **asyncio asynchronous processing**

This enables the system to efficiently process **multiple resume uploads simultaneously**, improving performance during bulk resume submissions.

---

## MongoDB Storage using PyMongo

All resumes and analysis results are stored in **MongoDB** using the **PyMongo library**.

Stored information includes:

* Resume text
* Extracted skills
* Experience details
* Similarity scores
* Candidate classification
* Generated interview questions

MongoDB allows flexible storage for **unstructured resume data**.

---

# Technologies Used

### Programming Language

* Python

### Backend Framework

* FastAPI

### Asynchronous Processing

* asyncio
* FastAPI concurrency

### Machine Learning / NLP

* Scikit-learn
* Text similarity techniques

### Clustering

* DBSCAN

### Pattern Matching

* Regex

### AI Integration

* Groq API

### Database

* MongoDB

### MongoDB Driver

* PyMongo

# System Architecture

![alt text](Assets/image.png)
---

# Installation

Clone the repository

```bash
git clone https://github.com/username/resume-matching-system.git
cd resume-matching-system
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the server

```bash
uvicorn main:app --reload
```

---

# Example Output

![alt text](Assets/image-1.png)

---

# Future Improvements

* Implement transformer-based NLP models
* Improve resume layout detection
* Add recruiter analytics dashboard
* Implement candidate ranking systems
* Support more document formats

---

# Conclusion

The Resume Analysis and Job Matching System demonstrates how machine learning, clustering algorithms, asynchronous APIs, and AI-powered question generation can be integrated to automate recruitment workflows. By combining **FastAPI concurrency, DBSCAN layout detection, regex-based experience extraction, MongoDB storage with PyMongo, and Groq AI integration**, the system provides a scalable and efficient solution for resume screening and candidate evaluation.