import openai
from typing import List
from fastapi import FastAPI
import os
import json
import uvicorn
from enum import Enum
from openai import OpenAI
from pydantic import BaseModel
import boto3
from botocore.exceptions import ClientError

class ModelsEnum(str, Enum):
    gpt_4o = "gpt-4o"
    gpt_4_turbo = "gpt-4-turbo"
    claude_3_sonnet="anthropic.claude-3-sonnet-20240229-v1:0"
    claude_3_haiku="anthropic.claude-3-haiku-20240307-v1:0"
    llama3_8b_instruct="meta.llama3-8b-instruct-v1:0"
    llama3_70b_instruct="meta.llama3-70b-instruct-v1:0"
    mistral_large="mistral.mistral-large-2402-v1:0"





class Message(BaseModel):
    role: str
    content: str
    def __init__(self, role, content):
        super().__init__(role=role, content=content)
        self.role = role
        self.content = content   

class RequestPayload(BaseModel):
    modelId: str
    max_tokens: int
    chat_message: str
    prior_messages: List[Message]


class ResponsePayload(BaseModel):
    response: str
    prior_messages: List[Message]

    def __init__(self,  response, prior_messages):
        super().__init__( response=response, prior_messages=prior_messages)
        self.response = response
        self.prior_messages = prior_messages
OPENAI_MODELS = [ModelsEnum.gpt_4o, ModelsEnum.gpt_4_turbo]
BEDROCK_MODELS = [ModelsEnum.claude_3_sonnet, ModelsEnum.claude_3_haiku, ModelsEnum.llama3_70b_instruct, ModelsEnum.llama3_8b_instruct, ModelsEnum.mistral_large]
client = OpenAI(api_key = 'REDACTED_OPENAI_KEY')
boto3_client = boto3.client("bedrock-runtime", region_name="us-west-2")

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
    system_message='You are an expert T SQL code analyzer. Your job is to analyze provided TSQL code and provide a  summary of what the code does in steps in english. If there is no TSQL code provide reject the request with cannot be processed message'
    return await process_chatcompletion_request(system_message, payload)



@app.post("/generateflow/storedproc/")
async def generate_flow_from_storedproc(payload: RequestPayload):
    #summarized_text = await summarize_storedproc(payload=payload)
    system_message = 'You are an expert in generating diagrams analyzing T SQL code.  Your job is to analyze the TSQL code provided and generate a diagram in mermaid syntax. Only include mermaid source in generated code and exclude following comma separated characters in generated code [,].'
    diagram_text= await process_chatcompletion_request( system_message, payload)
    return diagram_text

@app.get("/models")
async def list_models():
    enum_dict = {member.name: member.value for member in ModelsEnum}
    json_string = json.dumps(enum_dict)
    return json_string


async def process_chatcompletion_request(system_message: str, payload: RequestPayload):
    messages = []
    system_prompts = []
    if payload.modelId in OPENAI_MODELS:
        messages.append(Message('system',system_message))
        if payload.chat_message:
            new_chat_request = Message('user', payload.chat_message)
            messages.append(new_chat_request)
        if payload.prior_messages:
            messages.extend(payload.prior_messages)  
    else:
        system_prompts.append({"text":system_message})
        if payload.prior_messages:
            for  message in payload.prior_messages:
                messages.append({"role": message.role, "content": [{'text': message.content}]})
        if payload.chat_message:
            new_chat_request = {"role": "user", "content": [{"text": payload.chat_message}]}
            messages.append(new_chat_request)
    response_body=await process_chat_completion(messages, payload.modelId, payload.max_tokens, system_prompts=system_prompts)
    new_chat_response = Message( 'assistant',response_body)
    payload.prior_messages.append(Message('user', payload.chat_message))
    payload.prior_messages.append(new_chat_response)
    return ResponsePayload(response_body, payload.prior_messages)

async def process_chat_completion(messages, modelId: str, max_tokens: int, system_prompts):
    if modelId in OPENAI_MODELS:
        try:
            response = client.chat.completions.create(
                model=modelId,
                messages=messages,
                temperature=0.0,
                max_tokens = max_tokens,
                n=1
            )
            return response.choices[0].message.content
        except(ClientError, Exception) as e:
            print(f"ERROR: Can't invoke '{modelId}'. Reason: {e}")
            return f"ERROR: Can't invoke '{modelId}'. Reason: {e}"     
    elif modelId in BEDROCK_MODELS:
        try:
            # Send the message to the model, using a basic inference configuration.
            response = boto3_client.converse(
                modelId=modelId,
                messages=messages,
                system=system_prompts,
                inferenceConfig={"maxTokens": max_tokens, "temperature": 0.0, "topP": 0.9},
            )
            # Extract and print the response text.
            response_text = response["output"]["message"]["content"][0]["text"]
            return response_text
        except (ClientError, Exception) as e:
            print(f"ERROR: Can't invoke '{modelId}'. Reason: {e}")
            return f"ERROR: Can't invoke '{modelId}'. Reason: {e}"        
    else:
            print(f"ERROR: Can't invoke '{modelId}'. Reason: Unsupported Model.")
            return f"ERROR: Can't invoke '{modelId}'. Reason: Unsupported Model"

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