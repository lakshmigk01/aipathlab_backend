import openai
from typing import List
from fastapi import FastAPI
import os
import json
import uvicorn
from openai import OpenAI
from pydantic import BaseModel

class Message(BaseModel):
    role: str
    content: str
    def __init__(self, role, content):
        super().__init__(role=role, content=content)
        self.role = role
        self.content = content

class RequestPayload(BaseModel):
    chat_message: str
    prior_messages: List[Message]

    def __init__(self,  chat_message, prior_messages):
        super().__init__( chat_message=chat_message, prior_messages=prior_messages)
        self.chat_message = chat_message
        self.prior_messages = prior_messages

class ResponsePayload(BaseModel):
    response: str
    prior_messages: List[Message]

    def __init__(self,  response, prior_messages):
        super().__init__( response=response, prior_messages=prior_messages)
        self.response = response
        self.prior_messages = prior_messages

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
async def summarize_storedproc(payload: RequestPayload):
    if files == {}:
        await load_all_files()
    #return files['sp_Nightly Tracker.sql_doc.txt']
    response_body=files['sp_Nightly Tracker.sql_doc.txt']
    new_chat_request = {'role': 'user', 'content':payload.chat_message}
    new_chat_response = {'role': 'assistant', 'content':response_body}
    payload.prior_messages.append(new_chat_request)
    payload.prior_messages.append(new_chat_response)

    return ResponsePayload(response_body, payload.prior_messages)


@app.post("/generateflow_static/storedproc")
async def generate_flow_from_storedproc(payload: RequestPayload):
    if files == {}:
        await load_all_files()
    response_body=files['sp_Nightly Tracker.sql_mermaid.txt']
    new_chat_request = {'role': 'user', 'content':payload.chat_message}
    new_chat_response = {'role': 'assistant', 'content':response_body}
    payload.prior_messages.append(new_chat_request)
    payload.prior_messages.append(new_chat_response)

    return ResponsePayload(response_body, payload.prior_messages) 


@app.post("/summarizecode/storedproc/")
async def summarize_storedproc(payload: RequestPayload):
    summarized_text = analyze_stored_proc(payload)
    return summarized_text


@app.post("/generateflow/storedproc/")
async def generate_flow_from_storedproc(payload: RequestPayload):
    #summarized_text = await summarize_storedproc(payload=payload)
    diagram_text= generate_mermaid_flow_chart(payload)
    return diagram_text

    
def analyze_stored_proc(payload: RequestPayload):
    #     print(prompt)
    messages = [
        {'role': 'system', 'content': 'You are an expert T SQL code analyzer. Your job is to analyze provided TSQL code and provide a  summary of what the code does in steps in english. If there is no TSQL code provide reject the request with cannot be processed message'}
    ]
    
    return process_chatcompletion_request(messages, payload)

def generate_mermaid_flow_chart(stored_proc: RequestPayload):
 
    messages = [
        {'role': 'system', 'content': 'You are an expert in generating diagrams analyzing T SQL code.  Your job is to analyze the TSQL code provided and generate a diagram in mermaid syntax. Only include mermaid source in generated code and exclude following comma separated characters in generated code  [,].'}
    ]
    return process_chatcompletion_request(messages, stored_proc)


def process_chatcompletion_request(messages, payload: RequestPayload):
    if payload.chat_message:
        new_chat_request = {'role': 'user', 'content':payload.chat_message}
        messages.append(new_chat_request)
    if payload.prior_messages:
        messages.extend(payload.prior_messages)

    response = client.chat.completions.create(
        model='gpt-4o',
        messages=messages,
        temperature=0.0,
        max_tokens = 4000,
        n=1
    )
    #response_body= extract_json(response.choices[0].message.content)
    response_body=response.choices[0].message.content
    new_chat_response = {'role': 'assistant', 'content':response_body}
    payload.prior_messages.append(new_chat_request)
    payload.prior_messages.append(new_chat_response)
    return ResponsePayload(response_body, payload.prior_messages)

def extract_json(json_str):
    start = '```json'
    end = '```'
    return json.loads(json_str[json_str.find(start)+len(start):json_str.rfind(end)])


def create_file(json_str, file):
    f = open(file, "w")
    f.write(json.dumps(json_str))
    f.close()

async def load_all_files():
    for filename in os.listdir('./app/sample_files'):
        print('processing file '+ filename)
        files[filename]=read_file(filename)


def read_file(fileName):
    with open('./app/sample_files/'+fileName) as f:
        data = f.read() 
        return data