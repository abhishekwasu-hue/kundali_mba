import json, sys
from types import SimpleNamespace as NS
from datetime import date
from backend.app.schemas import KundliRequest
from backend.app import service
from backend.narrator.llm import payload
B={"birth_date":"1990-08-15","birth_time":"10:30","place_name":"Pune","latitude":18.5204,"longitude":73.8567}
d=KundliRequest(name="Deshpande Rohan",lang="en",consent_age=True,consent_storage=True,birth=B,
 karma={"job_title":"Engineer at Acme, call +91 98765 43210","responsibilities":"I am Rohan Deshpande, born 15-08-1990 10:30 in Pune","goals":["mail rohan.d@example.com","ph 9876543210"],"other_activities":["Rohan Deshpande Kothrud"],"goals_text":"phone ९८७६५४३२१० or (022) 2345.6789"},
 questions=[{"text":"I am Rohan Deshpande born 15/08/1990 at 10:30 Pune, when should I start a business?"}])
chart,tr,rep=service.compute(d.birth,date(2026,12,25))
p=payload(chart,tr,rep,service.person_of(d))
print(json.dumps({"person":p["person"],"questions":p["questions"]},ensure_ascii=False,indent=1))
