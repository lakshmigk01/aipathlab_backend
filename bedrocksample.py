import boto3
import json
from enum import Enum
from botocore.exceptions import ClientError
from pydantic import BaseModel

class ModelsEnum(str, Enum):
    gpt_4o = "gpt-4o"
    gpt_4_turbo = "gpt-4-turbo"
    claude_3_sonnet="anthropic.claude-3-sonnet-20240229-v1:0"
    claude_3_haiku="anthropic.claude-3-haiku-20240307-v1:0"
    llama3_8b_instruct="meta.llama3-8b-instruct-v1:0"
    llama3_70b_instruct="meta.llama3-70b-instruct-v1:0"
    mistral_large="mistral.mistral-large-2402-v1:0"






bedrock_runtime = boto3.client('bedrock-runtime', region_name='us-west-2')

# Set the model ID, e.g., Llama 3 8b Instruct.
model_id = "anthropic.claude-3-sonnet-20240229-v1:0"

# Start a conversation with the user message.
user_message = "USE [doe-form9-app-test-v0001-db] GO /****** Object: StoredProcedure [NPEFS].[NightlySummary] Script Date: 2/23/2024 1:23:28 PM ******/ SET ANSI_NULLS ON GO SET QUOTED_IDENTIFIER ON GO -- Author: Xxx -- Create date: 9/16/2023 -- Description: Rebuild all -- ============================================= CREATE PROCEDURE [NPEFS].[NightlySummary] @FiscalYear INT, @MappingYear INT AS BEGIN INSERT INTO npefs.RoutineLog VALUES(GETDATE(),NULL, @FiscalYear, @MappingYear, &#39;Truncating Tracker&#39;) TRUNCATE TABLE npefs.Tracker --IF EXISTS (SELECT CONSTRAINT_NAME FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS WHERE CONSTRAINT_TYPE = &#39;PRIMARY KEY&#39; AND TABLE_SCHEMA = &#39;npefs&#39; AND TABLE_NAME = &#39;Tracker&#39; AND CONSTRAINT_NAME = &#39;PK_Nightly_Tracker&#39;) --BEGIN -- ALTER TABLE npefs.Tracker DROP CONSTRAINT PK_Nightly_Tracker --END EXEC [npefs].[NightlyTracker] @fiscalyear, @mappingyear EXEC [npefs].[NightlyForm9Aggregate] @fiscalyear, @mappingyear SELECT &#39;success&#39; AS EndResult ENDUSE [doe-form9-app-test-v0001-db] GO /****** Object: StoredProcedure [NPEFS].[NightlySummary] Script Date: 2/23/2024 1:23:28 PM ******/ SET ANSI_NULLS ON GO SET QUOTED_IDENTIFIER ON GO -- Author: Xxx -- Create date: 9/16/2023 -- Description: Rebuild all -- ============================================= CREATE PROCEDURE [NPEFS].[NightlySummary] @FiscalYear INT, @MappingYear INT AS BEGIN INSERT INTO npefs.RoutineLog VALUES(GETDATE(),NULL, @FiscalYear, @MappingYear, &#39;Truncating Tracker&#39;) TRUNCATE TABLE npefs.Tracker --IF EXISTS (SELECT CONSTRAINT_NAME FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS WHERE CONSTRAINT_TYPE = &#39;PRIMARY KEY&#39; AND TABLE_SCHEMA = &#39;npefs&#39; AND TABLE_NAME = &#39;Tracker&#39; AND CONSTRAINT_NAME = &#39;PK_Nightly_Tracker&#39;) --BEGIN -- ALTER TABLE npefs.Tracker DROP CONSTRAINT PK_Nightly_Tracker --END EXEC [npefs].[NightlyTracker] @fiscalyear, @mappingyear EXEC [npefs].[NightlyForm9Aggregate] @fiscalyear, @mappingyear SELECT &#39;success&#39; AS EndResult END"
conversation = [
    {
        "role": "user", "content":  [{"text": user_message}]
    }
]

try:
    # Send the message to the model, using a basic inference configuration.
    response_streaming = bedrock_runtime.converse_stream(
        modelId=model_id,
        messages=conversation,
        inferenceConfig={"maxTokens": 512, "temperature": 0.5, "topP": 0.9},
    )

    for chunk in response_streaming["stream"]:
        if "contentBlockDelta" in chunk:
            text = chunk["contentBlockDelta"]["delta"]["text"]
            print(text, end="")

    # Extract and print the response text.
    #response_text = response["output"]["message"]["content"][0]["text"]
    #print(response_text)
except (ClientError, Exception) as e:
    print(f"ERROR: Can't invoke '{model_id}'. Reason: {e}")
    exit(1)