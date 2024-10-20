import openai
from typing import List, Optional
from fastapi import FastAPI
import os
import json
import uvicorn
from enum import Enum
from openai import OpenAI
from pydantic import BaseModel
import boto3
from botocore.exceptions import ClientError
from fastapi.responses import StreamingResponse


from models import models, LLMModelsEnum, OPENAI_MODELS, BEDROCK_MODELS, ModelEncoder
from fastapi.middleware.cors import CORSMiddleware


class Message(BaseModel):
    role: str
    content: str

    def __init__(self, role, content):
        super().__init__(role=role, content=content)
        self.role = role
        self.content = content

class Option(BaseModel):
    key: str
    value: str

class Source(Enum):
    TSQL = 'TSQL'
    COBOL = 'COBOL'
    JCL = 'JCL'    
    PYTHON = 'PYTHON'
    JAVA = 'JAVA'
    JSON = 'JSON'
    C ='C'

class Target(Enum):
    SUMMARIZE = 'SUMMARIZE'
    DIAGRAM = 'DIAGRAM'
    PYTHON = 'PYTHON'
    JAVA = 'JAVA'


class RequestPayload(BaseModel):
    modelId: str
    source: Optional[Source] = None
    target: Optional[Target] = None
    options: Optional[List[Option]] = None
    max_tokens: int
    chat_message: str
    prior_messages: List[Message]

class ResponsePayload(BaseModel):
    response: str
    prior_messages: List[Message]

    def __init__(self, response, prior_messages):
        super().__init__(response=response, prior_messages=prior_messages)
        self.response = response
        self.prior_messages = prior_messages



# TODO: Move this to a separate method and store secrets in secrets manager.
client = OpenAI(api_key='REDACTED_OPENAI_KEY')
boto3_client = boto3.client("bedrock-runtime", region_name="us-west-2")

files = {}
app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=["*"],
    allow_headers=["*"]
)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)


@app.get("/")
async def health():
    return {"OK"}

@app.get("/models")
async def list_llm_models():
    ai_models = {"models": models}
    return json.dumps(ai_models, cls=ModelEncoder)



def get_summarize_system_message(payload: RequestPayload):

    if payload.source == Source.TSQL:
        return 'You are an expert'+ payload.source.value +' code analyzer. Provide a paragraph summary of the following code:'+payload.source.value
    else:
        return 'You are an expert'+ payload.source.value +' code analyzer. Your job is to analyze provided '+payload.source.value+' code and provide a  summary of what the code does in steps in english. If there is no '+ payload.source.value+''' code provide reject the request with cannot be processed message. Generate the summary with two sections as detailed below:
        Summary: A summary of the code with detailed explanation in multiple paragraphs 
        Technical specification: A detailed summary of the code for a developer or technical lead so that can understand what the code does in a structured format
        '''

def get_diagram_system_message(payload: RequestPayload):
        system_message = ''
        if payload.source == Source.COBOL:
            system_message = 'You are an expert in analyzing '+ payload.source.value+'code and generating diagrams in mermaid format. Your job is to analyze the '+payload.source.value+''' code provided and generate flowchart diagram that best explains the flow in mermaid syntax. Follow the following rules to generate mermaid code and ensure generated mermaid code follows mermaid syntax strictly. 
                1. Replace literals enclosed in double quote with single quote in mermaid code. Do not generate any escape characters
                2. Replace left and right paranthesis with spaces
                3. Replace  data type definitions that follows PIC 9 with just Numeric in generated mermaid code
                4. Replace  data type definitions that follows PIC X with just Alpha in generated mermaid code
                5. Do not include any explanation in english and only generate mermaid code in generated output
            '''  
        elif payload.source == Source.JSON:
            system_message = 'You are an expert in  analyzing '+ payload.source.value+'code.  Your job is to analyze the '+payload.source.value+''' code provided and generate flowchart diagram that describes how the batch jobs are executed. Follow the following rules to generate mermaid code and ensure generated mermaid code follows mermaid syntax strictly. 
            1. Include job name in square braces for each node following memraid syntax
            2. Color jobs completed in green color, pending in blue color, failed in red color, pending jobs past due in red color
            3. Include job start, finish and scheduled start time and files processed
            4. Replace literals enclosed in double quote with single quote in mermaid code. Do not generate any escape characters
            5. Replace left and right square brackets with spaces
            6. Replace SQL functions such as GETDATE() without paranthesis as GETDATE
            7. Replace left and right paranthesis in generated mermaid code as spaces
            8. Do not include any explanation in english  and only generate mermaid code in generated output'''
        else:   
            system_message = 'You are an expert in  analyzing '+ payload.source.value+'code.  Your job is to analyze the '+payload.source.value+''' code provided and generate flowchart diagram that best explains the flow in mermaid syntax. Follow the following rules to generate mermaid code and ensure generated mermaid code follows mermaid syntax strictly. 
            1. Replace literals enclosed in double quote with single quote in mermaid code. Do not generate any escape characters
            2. Replace left and right square brackets with spaces
            3. Replace SQL functions such as GETDATE() without paranthesis as GETDATE
            4. Replace left and right paranthesis in generated mermaid code as spaces
            5. Do not include any explanation in english  and only generate mermaid code in generated output'''

        return system_message

def get_code_conversion_system_message(payload: RequestPayload):
    return 'Please convert the following code from '+payload.source.value+' to '+ payload.target.value+'. Ensure that the converted code is secure, follows best practices, and includes appropriate comments to explain the logic and any security measures taken. Comments should also explain the purpose of each major section of the code and any complex or non-obvious parts. The code should avoid known security vulnerabilities, such as SQL injection, cross-site scripting (XSS), or buffer overflow risks. Use built-in functions and libraries whenever possible to enhance security and maintainability. Exclude code explanation'

# 
@app.post("/aigateway")
async def aigateway_root(payload: RequestPayload):
    if payload.target == Target.SUMMARIZE:
        system_message = get_summarize_system_message(payload=payload)
        return await process_chatcompletion_request(system_message, payload)
    elif payload.target == Target.DIAGRAM:
        system_message=get_diagram_system_message(payload)
        payload.chat_message = payload.chat_message.replace('[', ' ').replace(']',' ').replace('|',' ')
        return  await process_chatcompletion_request(system_message, payload, True)
    elif payload.target == Target.JAVA or payload.target == Target.PYTHON:
        system_message = get_code_conversion_system_message(payload)
        return  await process_chatcompletion_request(system_message, payload)
    else:
        return 'Unsupported option'    
    
@app.post("/aigateway_stream")
async def aigateway_root(payload: RequestPayload):
    if payload.target == Target.SUMMARIZE:
        system_message = get_summarize_system_message(payload=payload)
        messages, system_prompts = setup_chat_messages(system_message, payload)    
        return StreamingResponse( process_chat_completion_stream(messages, payload.modelId, payload.max_tokens,
                                                  fix_response=False, system_prompts=system_prompts), media_type="event-stream")

    elif payload.target == Target.DIAGRAM:
        system_message=get_diagram_system_message(payload)      
        messages, system_prompts = setup_chat_messages(system_message, payload)    
        return StreamingResponse( process_chat_completion_stream(messages, payload.modelId, payload.max_tokens, fix_response=True,
                                                  system_prompts=system_prompts), media_type="event-stream")

    elif payload.target == Target.JAVA or payload.target == Target.PYTHON:
        system_message = get_code_conversion_system_message(payload)
        messages, system_prompts = setup_chat_messages(system_message, payload)    
        return StreamingResponse( process_chat_completion_stream(messages, payload.modelId, payload.max_tokens, fix_response=False,
                                                  system_prompts=system_prompts), media_type="event-stream")

    else:
        return 'Unsupported option'  
    
# Sets up prompt and system message for open_ai and bedrock models
# Helper function invoked prior to calling chat completion by both sequential and streaming endpoints
def setup_chat_messages(system_message, payload):
    messages = []
    system_prompts = []
    if payload.modelId in OPENAI_MODELS:
        messages.append(Message('system', system_message))
        if payload.prior_messages:
            messages.extend(payload.prior_messages)
        if payload.chat_message:
            new_chat_request = Message('user', payload.chat_message)
            messages.append(new_chat_request)
    else:
        system_prompts.append({"text": system_message})
        if payload.prior_messages:
            for message in payload.prior_messages:
                messages.append({"role": message.role, "content": [{'text': message.content}]})
        if payload.chat_message:
            new_chat_request = {"role": "user", "content": [{"text": payload.chat_message}]}
            messages.append(new_chat_request)
    return messages,system_prompts


@app.post("/summarizecode/storedproc/")
async def summarize_storedproc(payload: RequestPayload):
    system_message = 'You are an expert T SQL code analyzer. Your job is to analyze provided TSQL code and provide a  summary of what the code does in steps in english. If there is no TSQL code provide reject the request with cannot be processed message'
    return await process_chatcompletion_request(system_message, payload)

@app.post("/summarizecode_stream/storedproc/")
async def summarize_storedproc_stream(payload: RequestPayload):
    system_message = 'You are an expert T SQL code analyzer. Your job is to analyze provided TSQL code and provide a  summary of what the code does in steps in english. If there is no TSQL code provide reject the request with cannot be processed message'
    messages, system_prompts = setup_chat_messages(system_message, payload)    
    return StreamingResponse( process_chat_completion_stream(messages, payload.modelId, payload.max_tokens,
                                                  system_prompts=system_prompts), media_type="event-stream")


@app.post("/generateflow/storedproc/")
async def generate_flow_from_storedproc(payload: RequestPayload):
    #summarized_text = await summarize_storedproc(payload=payload)
    system_message = 'You are an expert in generating diagrams analyzing T SQL code.  Your job is to analyze the TSQL code provided and generate a diagram in mermaid syntax. Only include mermaid source in generated code and exclude following comma separated characters in generated code [,].'
    diagram_text = await process_chatcompletion_request(system_message, payload)
    return diagram_text

@app.post("/generateflow_stream/storedproc/")
async def generate_flow_from_storedproc_stream(payload: RequestPayload):
    #summarized_text = await summarize_storedproc(payload=payload)
    system_message = 'You are an expert in generating diagrams analyzing T SQL code.  Your job is to analyze the TSQL code provided and generate a diagram in mermaid syntax. Only include mermaid source in generated code and exclude following comma separated characters in generated code [,].'
    messages, system_prompts = setup_chat_messages(system_message, payload)    
    return StreamingResponse( process_chat_completion_stream(messages, payload.modelId, payload.max_tokens,
                                                  system_prompts=system_prompts), media_type="event-stream")

# Method used for non-streaming synchronous chat requests
# Formats output in json format including prior messages in the response payload. Not required for streaming method
async def process_chatcompletion_request(system_message: str, payload: RequestPayload, fix_response: bool = False):
    messages, system_prompts = setup_chat_messages(system_message, payload)
    response_body = await process_chat_completion(messages, payload.modelId, payload.max_tokens,
                                                  system_prompts=system_prompts)
    if fix_response:
        response_body=fix_response_str(response_body)
    new_chat_response = Message('assistant', response_body)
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
                max_tokens=max_tokens,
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

def process_chat_completion_stream(messages, modelId: str, max_tokens: int,  fix_response: bool , system_prompts):
    if modelId in OPENAI_MODELS:
        try:
            streaming_response = client.chat.completions.create(
                model=modelId,
                messages=messages,
                temperature=0.0,
                max_tokens=max_tokens,
                stream=True,
                n=1
            )
            for chunk in streaming_response:
                if chunk.choices[0].delta.content:
                    text = chunk.choices[0].delta.content
                    if fix_response:
                        text = fix_response_str(text)
                    yield text
        except(ClientError, Exception) as e:
            print(f"ERROR: Can't invoke '{modelId}'. Reason: {e}")
            yield f"ERROR: Can't invoke '{modelId}'. Reason: {e}"
    elif modelId in BEDROCK_MODELS:
        try:
            # Send the message to the model, using a basic inference configuration.
            streaming_response = boto3_client.converse_stream(
                modelId=modelId,
                messages=messages,
                system=system_prompts,
                inferenceConfig={"maxTokens": max_tokens, "temperature": 0.0, "topP": 0.9},
            )
            for chunk in streaming_response["stream"]:
                    if 'contentBlockDelta' in chunk:
                        text = chunk["contentBlockDelta"]["delta"]["text"]
                        if fix_response:
                            text = fix_response_str(text)
                        yield text
        except (ClientError, Exception) as e:
            print(f"ERROR: Can't invoke '{modelId}'. Reason: {e}")
            yield f"ERROR: Can't invoke '{modelId}'. Reason: {e}"
    else:
        print(f"ERROR: Can't invoke '{modelId}'. Reason: Unsupported Model.")
        yield f"ERROR: Can't invoke '{modelId}'. Reason: Unsupported Model"


# TODO: Move all the json and file processing utility methods to helper / util package
def extract_json(json_str):
    start = '```json'
    end = '```'
    return json.loads(json_str[json_str.find(start) + len(start):json_str.rfind(end)])


def create_file(json_str, file):
    f = open(file, "w")
    f.write(json.dumps(json_str))
    f.close()


async def load_all_files():
    for filename in os.listdir('./app/sample_files'):
        print('processing file ' + filename)
        files[filename] = read_file(filename)


def read_file(fileName):
    with open('./app/sample_files/' + fileName) as f:
        data = f.read()
        return data
    
def fix_response_str(response_str: str):
     return response_str.replace('(', ' ').replace(')', ' ')
