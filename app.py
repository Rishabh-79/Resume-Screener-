from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.concurrency import run_in_threadpool
import pdfplumber
import re
import os
from transformers import pipeline
from sentence_transformers import SentenceTransformer,util
from rapidfuzz import fuzz
from datetime import datetime
from detector import detection
from DB_Insertor import Connection
from groq import Groq
import asyncio

ai_client=Groq(api_key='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')
model=pipeline("zero-shot-classification", model="facebook/bart-large-mnli", device=-1)
stfr=SentenceTransformer('all-MiniLM-L6-v2')
app=FastAPI()
templates = Jinja2Templates(directory="templates")

async def process_resume(file, j, s, idx):
    if file.filename == '':
        return {"error": f"File {idx} is empty"}

    path = os.path.join("UploadFolder", f"resume_{idx}.pdf")

    # Save file
    with open(path, "wb") as f:
        content = await file.read()
        f.write(content)

    # Extract text
    with pdfplumber.open(path) as pdf:
        text = "\n".join(p.extract_text(layout=True) or "" for p in pdf.pages)
        pw=pdf.pages[0].width

    # pipeline
    a = detection(path,pw)
    
    await run_in_threadpool(a.detect_headers)
    text = await run_in_threadpool(a.clustering)
    #print("HELLOOOOOOOOOOOOO",text)

    
    # Run backend
    result = await run_in_threadpool(run_backend, text, j, s)
    original=text.strip().splitlines()
    person=original[0]+original[1]
    print(person)

    c = Connection()
    await run_in_threadpool(c.insert, text, result[0])

    return {
        "filename": file.filename,
        "score": result[0],
        "rec": result[1],
        "ques": result[3],
        "info": person
    }


#The Heavy AI backend processing 
def run_backend(text,j,s):
    Calculator=ScoreCalc(text,j,s)
    similarity_result=Calculator.Similar()
    years=Calculator.extract_exp()
    fit=Calculator.fitting()
    Skill_presence=Calculator.skill_points()
    '''
    print("Similarity: ", similarity_result)
    print("Fit: ", fit)
    print("SKills: ", Skill_presence)
    '''
    final_result=finalscore(Skill_presence, fit["labels"],similarity_result, years)
    response = ai_client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
        {"role": "user", "content": f"JD: {j} \n Resume: {text} \n Missing skills: {final_result[2]} \n Give 3 interview questions targetted on the weak points and missing skills for this given resume and jd. DO NOT DO ANYTHING MORE. DO NOT GIVE EXPECTED ANSWERS AND STUFF LIKE THAT. ONLY THE 3 QUESTIONS"}
    ])
    final_result.append(response.choices[0].message.content)
    final_result.append(text[0]+"\n"+text[1])
    return final_result


#Find out the overlap ratio between two sections provided
def overlap(a, b):
    tokens_a = set(re.findall(r'\w+', a.lower()))
    tokens_b = set(re.findall(r'\w+', b.lower()))
    if not tokens_a or not tokens_b:
        return 0
    return len(tokens_a & tokens_b) / len(tokens_a | tokens_b) 

#Extract the experience in years using REGEX Pattern Matching
def extract_exp_years(text):
    pattern = r'(?:[A-Z][a-z]{2}\s+)?(\d{4})\s*-\s*(?:[A-Z][a-z]{2}\s+)?(Present|\d{4})'
    matches = re.findall(pattern, text)

    total = 0
    current_year = datetime.today().year

    for start_year, end_year in matches:
        y1 = int(start_year)
        y2 = current_year if end_year.lower() == "present" or end_year.lower()=="now" else int(end_year)
        total += abs(y2 - y1)

    return total

#This would split the page into two sections whenever called
def LR_extraction(text):
    left=""
    right=""
    with pdfplumber.open("./UploadFolder/abc.pdf") as pdf:
        for page in pdf.pages:
            mid=page.width/2
            words=page.extract_words(use_text_flow=True)
            Left=False
            Right=False
            Found=False
            for w in words:
                if (w['text'].lower()=="work" or w['text'].lower()=='experience') and Found != True:
                    if w['x0']<mid:
                        Left=True
                        Found=True
                    else:
                        Right=True
                        Found=True
                if Left:
                    if w["x0"]<mid:
                        left+=w['text']
                elif Right:
                    if w["x0"]>mid:
                        right+=w['text']

    final=left+right
    return final

#Calculates the final score of the resume and the breccomendation to improve
def finalscore(skill, fit, sim, years):
    Reccomendation=""
    if 'Good fit' == fit[0]:
        fs=1
    elif 'Neutral fit' == fit[0]:
        fs=0.6
    elif 'Bad fit' == fit[0]:
        fs=0.35
        Reccomendation+="Your resume doesnt seem to fit with the job description\n"

    skillScore=(skill["Hard_check"]*0.4)+skill["fuzzy_check"]*0.6

    if len(skill["Absent"])!=0:
        Rec='The following Skills are missing: \n'
        for i in skill["Absent"]:
            Rec=Rec+i+'\n'
        Reccomendation+=Rec
    
    if sim<0.4:
        Reccomendation+="Your skills and experience arent aligned with the job description\n"
    
    if skill["fuzzy_absent"]:
        rec="Need more experience in the following skills:\n"
        for i in skill["fuzzy_absent"]:
            rec=rec+i+"\n"

    if Reccomendation=='':
        Reccomendation="Good fit for the job. No Reccomendations"
    
    #50% for Skill presence, 20% for hypothesis testing, 30% for semantic similarity and years on top of it
    return [abs((((skillScore*50)+(fs*20)+(sim*30))*0.8)+20) + years, Reccomendation, skill['Absent']]


class ScoreCalc:
    def __init__(self,resume,jd,skills):
        self.resume=resume
        self.jd=jd
        self.skills=skills

        lines=self.resume.splitlines()
        lines=lines[2:]
        self.summary={}
        for i in range(len(lines)):
            vals=''
            keys=''
            if len(lines[i].split())<4 and lines[i].isupper():
                keys=lines[i]
                for j in range(i+1, len(lines)):
                    if len(lines[j].split())<4 and lines[j].isupper():
                        break
                    vals=vals+lines[j]+' \n'
                self.summary[keys]=vals
                continue
        
        self.smr=''
        self.edu=''
        self.exp=''
        self.skill=''

        for i in self.summary.keys():
            if "summary" in i.lower() or "about" in i.lower():
                self.smr=self.summary[i]
            if "skill" in i.lower() or "skills" in i.lower():
                self.skill=self.summary[i]
            if "experience" in i.lower() or "work" in i.lower():
                self.exp=self.summary[i]
            if "education" in i.lower():
                self.edu=self.summary[i]

    #Checks semantic similarity using sentenceTransformers
    def Similar(self):
        
            
        self.resume_summary=self.summary

        JD_encoded=stfr.encode(self.jd,convert_to_tensor=True)

        if self.smr:
            Summary_encoded=stfr.encode(self.smr,convert_to_tensor=True)
            summary_score=util.cos_sim(Summary_encoded,JD_encoded)
        else:
            summary_score=0
        
        if self.skill:
            skill_encoded=stfr.encode(self.skill,convert_to_tensor=True)
            skill_score=util.cos_sim(skill_encoded,JD_encoded)
        else:
            skill_score=0
        
        if self.exp:
            Exp_encoded=stfr.encode(self.exp, convert_to_tensor=True)
            exp_score=util.cos_sim(Exp_encoded,JD_encoded)
        else:
            exp_score=0

        '''
        for i in self.summary:
            print(i)
        '''
        return float((skill_score*0.5)+(exp_score*0.3)+(summary_score*0.2))
    
    #Checks if the resume is a good fit using hypothesis testing 
    def fitting(self):
        
        label=["Good fit", "Bad fit", "Neutral fit"]

        result = model(self.resume, label, hypothesis_template="This resume has experiences required for the job and is a {} for the following job description: "+self.jd)
        return result
    
    #Uses Hard and fuzzy matches to find out if the skills are present
    def skill_points(self):
        skillList=self.skills.split(",")
        Present=[]
        Absent=[]
        res=self.resume.lower()
        exp=''
        skill=''
        for i in self.resume_summary.keys():
            if "skill" in i.lower() or "skills" in i.lower():
                skill=self.resume_summary[i]
            elif "experience" in i.lower() or "work" in i.lower():
                exp=self.resume_summary[i]

        sentences=self.skill.splitlines()
        sentences.extend(self.exp.splitlines())

        print("\n\n\n\n", sentences, "\n\n\n")
        result={}
        for i in self.skills.split(','):
            best_score=0
            for j in sentences:
                score=fuzz.partial_ratio(i,j)
                if score>best_score:
                    best_score=score
            
            if best_score>70:
                result[i]=best_score
        #print(result)

        for i in skillList:
            if i.strip().lower() in res:
                Present.append(i.strip().lower())
            else:
                Absent.append(i.strip().lower())
        FA=[]
        for i in skillList:
            if i.strip().lower() in result.keys():
                pass
            else:
                FA.append(i.strip().lower())
        
        return {"Present":Present, "Absent":Absent, "Hard_check":len(Present)/len(skillList), "fuzzy_check":len(result.keys())/len(skillList), "fuzzy_absent":FA}
    
    #Extract the experience
    def extract_exp(self):
        if overlap(self.exp, self.edu)>0.5:
            text=LR_extraction(self.exp)
            yrs=extract_exp_years(text)
            #print("\n\n\n HELLOOOOOOOOOOOOOOOOOOOOOOOO")
            #print(yrs)
            return yrs
            
        yrs=extract_exp_years(self.exp)
        #print(yrs)
        return yrs/2

@app.get('/')
async def home(request : Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request}
    )

@app.post('/')
async def process(request: Request):
    form = await request.form()

    files = form.getlist("resumeUpload")
    j = form.get("JD")
    s = form.get("skills")

    if not files:
        return {"error": "Upload at least one file"}

    tasks = [
        process_resume(file, j, s, idx)
        for idx, file in enumerate(files)
    ]

    results = await asyncio.gather(*tasks)

    return templates.TemplateResponse("index.html", {
        'request': request,
        'p': True,
        'results': results  
    })