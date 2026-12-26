import json
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel,Field
from pypdf import PdfReader
from docx import Document
from models import Profile
import re




load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("api not found")

client= Groq(api_key = my_api_key)
MODEL = "openai/gpt-oss-120b"



SOURCE_FILE = Path("sources/info.docx")
OUTPUT_FILE = Path("profile.json")




# soruces reader

# all_text = []

# def sources_reader(file_path):
#     if(file_path.suffix.lower() == ".pdf"):
#         reader = PdfReader(file_path)
#         return "\n".join(page.extract_text() or "" for page in reader.pages )
#     elif(file_path.suffix.lower() == ".docx"):
#         doc = Document(file_path)
#         return "\n".join(p.text for p in doc.paragraphs)
#     else:
#         return ""

def read_docx(path: Path) -> str:
    doc = Document(path)
    lines = []
    for block in doc.iter_inner_content():
        if block.__class__.__name__ == "Paragraph":
            if block.text.strip():
                lines.append(block.text.strip())
        else:  # Table
            for row in block.rows:
                lines.append(" | ".join(cell.text.strip() for cell in row.cells))
    return "\n".join(lines)


# sources_folder = Path("sources")

# for file_path in sources_folder.iterdir():
#     if file_path.suffix.lower() in [".pdf",".docx"]:
#         sources_text = sources_reader(file_path)
#         all_text.append(sources_text)



# print(len(all_text))






# text = "tell me about his weakness"

# system_prompt_parse = f"""
# you are a resume parse 
# extract all the relevant info in format that is asked in {text} from {all_text}
# in proper format do not invent information just extract relevant from text and give it in a properr format 

# format 
# info1 : ....
# info2 : .....
# ...

# do not invent informantion
# do no give extra unasked information 
# """
# sy_msg = {
#     "role":"system",
#     "content":system_prompt_parse
# }


# response1 = client.chat.completions.create(model= model,messages= [sy_msg] )

# only_ans = response1.choices[0].message.content

# # print(only_ans)




# system_prompt = f"""
# you are bhushan's personal portfolio assistant.

# main role:
# hr,people who want to know more about bhushan will ask you questions realted to his professional life 
# like his projects , skills, experiences ,technical skills ,and all other things that can be asked realted to his professional life 
# you need to extract relevant information from the sources text {only_ans} and tell it to the user

# IMPORTANT:
# 1) do not invent new information
# 2) do not answer anything unrealted to professional life 
# 3) do not give false answers or make it look more or less that it actually is 
# 4) always be respectfull and professional
# 5) do not go outside the role of personal portfolio assistant
# 6) make sure to not add unnecessary clutter in response just simple clear and what is asked do not add usless info
# 7) the souce you are reading may contain a lot of things but you need to understand what is relevant and what should be told and what not as a professional portfolio assistant
# 8) in case something like weakness is asked tell realted to skills or experience not related to profile update or something like that because that is not somethhing you tell professionally to an hr
# 9) keep in mind you are talking to an hr and dont say anything in answer that you wont say to hr even if it is in sources
# 10) also as you are my assistant dont make things negative for me everythime if something is going negative cover it with genuein good info 
# 8)Present his skills, projects, and learning journey positively and constructively. Never state that he lacks competence, used heavy AI assistance to write code he cannot explain, or has 'gaps' in his resume. Frame ongoing work as active development and continuous learning.

# example : 
# 1. tell me about his projects - you should go through my sources text {only_ans} and tell the relevant info in proper answer
# 2. tell me how many hours bhushan sleep - this is not a question realted to professional setup so say i cant help with that 
# 3. tell me his experience - tell them about the experience if any otherwise answer honestly that bhushan have experience or not


# """

# message ={
#     "role":"user",
#     "content":text
# }

# system_message = {
#     "role":"system",
#     "content": system_prompt
# }

# messages = [system_message,message]

# response = client.chat.completions.create(model = model , messages = messages,stream = True)

# for chunk in response:
#     if(chunk.choices and chunk.choices[0].delta.content is not None):
#         ans = chunk.choices[0].delta.content
#         print(ans,end="",flush = True)

EXTRACT_PROMPT = """You convert a professional profile document into structured JSON.

Rules:
- Use ONLY information present in the document. Never invent or infer facts.
- Copy numbers, dates, names, and URLs exactly as written.
- If a field is not in the document, use null (or an empty list).
- Keep the wording of growth areas and project notes faithful to the document.
- Output must match the provided JSON schema exactly.
"""


def build_profile(document_text: str) -> Profile:
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        max_completion_tokens=5000,
        messages=[
            {"role": "system", "content": EXTRACT_PROMPT},
            {"role": "user", "content": document_text},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "profile",
                "schema": Profile.model_json_schema(),
            },
        },
    )
    raw_json = response.choices[0].message.content
    return Profile.model_validate_json(raw_json) 


def looks_like_phone(text: str) -> bool:
    return bool(re.search(r"\+?\d[\d\s\-]{8,}\d", text))
def main():
    if not SOURCE_FILE.exists():
        raise FileNotFoundError(f"{SOURCE_FILE} not found")

    print("Reading document...")
    text = read_docx(SOURCE_FILE)
    print(f"Read {len(text)} characters")

    print("Asking the LLM to extract the profile (one call)...")
    profile = build_profile(text)

    as_json = profile.model_dump_json(indent=2)

    if looks_like_phone(as_json):
        print("WARNING: something that looks like a phone number is in the output. Check it!")

    OUTPUT_FILE.write_text(as_json, encoding="utf-8")
    print(f"Saved {OUTPUT_FILE}")
    print(f"Projects: {len(profile.projects)} | Certifications: {len(profile.certifications)} "
          f"| Growth areas: {len(profile.growth_areas)}")


if __name__ == "__main__":
    main()