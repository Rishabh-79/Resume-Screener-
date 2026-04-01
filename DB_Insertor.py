from pymongo import MongoClient
class Connection:
    def __init__(self):
        Con="mongodb://localhost:27017/"

        self.client = MongoClient(Con)

        db=self.client["Resume_Data"]
        self.collection=db["Resume_Screener"]

    def insert(self, r, score):
        d = {}
        i = 0
        r=r.splitlines()
        while i < len(r):
            #print(r[i])
            if "-TITLE" in r[i]:
                title = r[i].replace("-TITLE", "").strip()
                section = []

                j = i + 1
                while j < len(r) and "-TITLE" not in r[j]:
                    section.append(r[j])
                    #print([r[j]])
                    j += 1
                    

                d[title] = section
                i = j  
            else:
                i += 1
        d["Final Score"]=score
        #print(d)
        self.collection.insert_one(d)

    def close_con(self):
        self.client.close()