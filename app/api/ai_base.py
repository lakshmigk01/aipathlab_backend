import openai
from fastapi import FastAPI
import os
import json
import uvicorn
from openai import OpenAI
from pydantic import BaseModel

class Payload(BaseModel):
    body: str



client = OpenAI(api_key = 'REDACTED_OPENAI_KEY')
files = {}
app = FastAPI()
#lambda_handler = Mangum(app)

if __name__ == "__main__":
   uvicorn.run(app, host="0.0.0.0", port=8000)


@app.get("/")
async def health():
 return { "OK"}

@app.post("/summarizecode_static/storedproc")
async def summarize_storedproc(payload):
    if files == {}:
        await load_all_files()
    return files['sp_Nightly Tracker.sql_doc.txt']

@app.post("/generateflow_static/storedproc")
async def generate_flow_from_storedproc(payload):
    if files == {}:
        await load_all_files()
    return files['sp_Nightly Tracker.sql_mermaid.txt']


@app.post("/summarizecode/storedproc/")
async def summarize_storedproc(payload):
    file_contents = payload
    summarized_text = analyze_stored_proc(file_contents)
    return summarized_text


@app.post("/generateflow/storedproc/")
async def generate_flow_from_storedproc(payload):
    #summarized_text = await summarize_storedproc(payload=payload)
    diagram_text= generate_mermaid_flow_chart(payload)
    return diagram_text

async def load_all_files():
    for filename in os.listdir('./app/sample_files'):
        print('processing file '+ filename)
        files[filename]=read_file(filename)


def read_file(fileName):
    with open('./app/sample_files/'+fileName) as f:
        data = f.read() 
        return data
    
def analyze_stored_proc(stored_proc):

    #     print(prompt)
    messages = [
        {'role': 'system', 'content': 'You are an expert T SQL code analyzer. Your job is to analyze provided TSQL code and provide a  summary of what the code does in json format as steps'},
        {'role': 'user', 'content': stored_proc}
    ]

    response = client.chat.completions.create(
        model='gpt-4-turbo-preview',
        messages=messages,
        temperature=0.0,
        max_tokens = 4000,
        n=1
    )
    return extract_json(response.choices[0].message.content)

def generate_mermaid_flow_chart(stored_proc):
    #     print(prompt)
    messages = [
        {'role': 'system', 'content': 'You are an expert in generating diagrams analyzing T SQL code.  Your job is to analyze the TSQL code provided and generate a diagram in mermaid syntax. Only include mermaid source in generated code and exclude following comma separated characters in generated code  [,].'},
        {'role': 'user', 'content': stored_proc}
    ]

    response = client.chat.completions.create(
        model='gpt-4-turbo-preview',
        messages=messages,
        temperature=0.2,
        max_tokens = 4000,
        n=1
    )
    return response.choices[0].message.content

def extract_json(json_str):
    start = '```json'
    end = '```'
    return json.loads(json_str[json_str.find(start)+len(start):json_str.rfind(end)])


def create_file(json_str, file):
    f = open(file, "w")
    f.write(json.dumps(json_str))
    f.close()