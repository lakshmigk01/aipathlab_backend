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
from fastapi.responses import StreamingResponse

class ModelsEnum(str, Enum):
    gpt_4o = "gpt-4o"
    gpt_4_turbo = "gpt-4-turbo"
    claude_3_sonnet="anthropic.claude-3-sonnet-20240229-v1:0"
    claude_3_haiku="anthropic.claude-3-haiku-20240307-v1:0"
    llama3_8b_instruct="meta.llama3-8b-instruct-v1:0"
    llama3_70b_instruct="meta.llama3-70b-instruct-v1:0"
    mistral_large="mistral.mistral-large-2402-v1:0"

client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

# Set the model ID, e.g., Llama 3 8b Instruct.
model_id = "gpt-4o"

# Start a conversation with the user message.
user_message = "USE [doe-form9-app-test-v0001-db] GO /****** Object: StoredProcedure [NPEFS].[NightlySummary] Script Date: 2/23/2024 1:23:28 PM ******/ SET ANSI_NULLS ON GO SET QUOTED_IDENTIFIER ON GO -- Author: Xxx -- Create date: 9/16/2023 -- Description: Rebuild all -- ============================================= CREATE PROCEDURE [NPEFS].[NightlySummary] @FiscalYear INT, @MappingYear INT AS BEGIN INSERT INTO npefs.RoutineLog VALUES(GETDATE(),NULL, @FiscalYear, @MappingYear, &#39;Truncating Tracker&#39;) TRUNCATE TABLE npefs.Tracker --IF EXISTS (SELECT CONSTRAINT_NAME FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS WHERE CONSTRAINT_TYPE = &#39;PRIMARY KEY&#39; AND TABLE_SCHEMA = &#39;npefs&#39; AND TABLE_NAME = &#39;Tracker&#39; AND CONSTRAINT_NAME = &#39;PK_Nightly_Tracker&#39;) --BEGIN -- ALTER TABLE npefs.Tracker DROP CONSTRAINT PK_Nightly_Tracker --END EXEC [npefs].[NightlyTracker] @fiscalyear, @mappingyear EXEC [npefs].[NightlyForm9Aggregate] @fiscalyear, @mappingyear SELECT &#39;success&#39; AS EndResult ENDUSE [doe-form9-app-test-v0001-db] GO /****** Object: StoredProcedure [NPEFS].[NightlySummary] Script Date: 2/23/2024 1:23:28 PM ******/ SET ANSI_NULLS ON GO SET QUOTED_IDENTIFIER ON GO -- Author: Xxx -- Create date: 9/16/2023 -- Description: Rebuild all -- ============================================= CREATE PROCEDURE [NPEFS].[NightlySummary] @FiscalYear INT, @MappingYear INT AS BEGIN INSERT INTO npefs.RoutineLog VALUES(GETDATE(),NULL, @FiscalYear, @MappingYear, &#39;Truncating Tracker&#39;) TRUNCATE TABLE npefs.Tracker --IF EXISTS (SELECT CONSTRAINT_NAME FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS WHERE CONSTRAINT_TYPE = &#39;PRIMARY KEY&#39; AND TABLE_SCHEMA = &#39;npefs&#39; AND TABLE_NAME = &#39;Tracker&#39; AND CONSTRAINT_NAME = &#39;PK_Nightly_Tracker&#39;) --BEGIN -- ALTER TABLE npefs.Tracker DROP CONSTRAINT PK_Nightly_Tracker --END EXEC [npefs].[NightlyTracker] @fiscalyear, @mappingyear EXEC [npefs].[NightlyForm9Aggregate] @fiscalyear, @mappingyear SELECT &#39;success&#39; AS EndResult END"
conversation = [
    {
        "role": "user", "content":  user_message
    }
]

try:
            streaming_response = client.chat.completions.create(
                model=model_id,
                messages=conversation,
                temperature=0.0,
                max_tokens=2000,
                stream=True,
                n=1
            )
            full_text = ''
            for chunk in streaming_response:
                if chunk.choices[0].delta.content:
                    text = chunk.choices[0].delta.content
                    print(text)
                    full_text = full_text + text
            print(full_text)
                
                
except(ClientError, Exception) as e:
            print(f"ERROR: Can't invoke '{model_id}'. Reason: {e}")
