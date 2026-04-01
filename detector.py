from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
import fitz
import operator as o
import pdfplumber

known_headers = ["education", "skills", "experience", "work", "summary", "about", "certification", "project","contact","contact information","profile","professional summary","summary","objective","skills","technical skills",
    "core competencies","experience", "work experience", "professional experience","employment history","education","projects",
    "certifications","achievements","awards","publications","research","internships","leadership","volunteer experience","activities",
    "languages","interests","hobbies","references"]

class detection:
    def __init__(self,file,pw):
        self.file=file
    
    def detect_headers(self):
        self.texts=[]
        self.headers=[]
        doc=fitz.open(self.file)
        count=0
        for page in doc:
            blocks=page.get_text('dict')["blocks"]
            count+=1
            for block in blocks:
                
                if "lines" in block:
                    for line in block["lines"]:
                        for span in line["spans"]:
                            
                            text = span["text"]
                            is_keyword = any(i in text.lower() for i in known_headers)

                            if (
                            len(text) < 30 and
                            len(text.split()) <= 4 and
                            ((text.isupper() and is_keyword) or (is_keyword and (span["flags"] & 2**4)) )
                            ):
                                self.headers.append(text.lower())
                        
                        x0, y0, x1, y1 = span["bbox"]
                        self.texts.append([x0, (y0+y1)/2, x1-x0, y1-y0, text, count])
    
    def clustering(self):

        total=len(self.texts)

        pagewise_text={}
        for i in self.texts:
            page=pagewise_text.get(i[5], [])
            page.append(i)
            pagewise_text[i[5]]=page
        
        self.final_resume=[]
        
        for page in pagewise_text:

            self.texts=pagewise_text[page]

            x=[[i[:2] for i in self.texts]]

            x_scaled=StandardScaler().fit_transform(x[0])

            dbs=DBSCAN(eps=0.6, min_samples=8)
            labels=dbs.fit_predict(x_scaled)
            self.sections={}
            for i in range(len(labels)):
                Text_Clustered=self.sections.get(labels[i], [])
                Text_Clustered.append([self.texts[i][1],self.texts[i][4]])
                self.sections[labels[i]]=Text_Clustered
            #print(len(self.sections[1])/total, "\n", len(self.sections[0])/total)
            if len(self.sections[1])/total<0.22 or len(self.sections[0])/total<0.22:
                #print("HEY I AM HERE")
                with pdfplumber.open(self.file) as pdf:
                    final_text = "\n".join(p.extract_text(layout=True) or "" for p in pdf.pages)
                    for i in final_text.splitlines():
                        if i.lower() in self.headers:
                            self.final_resume.append(i+"-TITLE")
                        else:
                            self.final_resume.append(i)
                    return "\n".join(self.final_resume).strip()

            final_text=[]

            for i in self.sections:
                sorted_text=[]
                for j in self.sections[i]:
                    sorted_text.append(j)

                sorted_text.sort(key=o.itemgetter(0))
                for p in sorted_text:
                    final_text.append(p)

            print("\n\n\n", sorted(final_text, key=o.itemgetter(0)))
            for i in final_text:
                if i[1].lower() in self.headers:
                    self.final_resume.append(i[1]+"-TITLE")
                else:
                    self.final_resume.append(i[1])
        '''
        print("\n\nRESUME STARTS HERE \n\n")
        for i in self.sections:
            print(i, '\n\n\n', self.sections[i])
        '''
        return "\n".join(self.final_resume).strip()
