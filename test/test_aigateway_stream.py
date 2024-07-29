import requests

url = "http://localhost:8000/aigateway_stream"

test_tsql_summary_data = {
 "modelId" : "gpt-4o",
  "max_tokens": 2000,
  "source": "TSQL",
  "target": "SUMMARIZE",
  "chat_message": "USE [doe-form9-app-test-v0001-db] GO /****** Object: StoredProcedure [NPEFS].[NightlySummary] Script Date: 2/23/2024 1:23:28 PM ******/ SET ANSI_NULLS ON GO SET QUOTED_IDENTIFIER ON GO -- Author: Xxx -- Create date: 9/16/2023 -- Description: Rebuild all -- ============================================= CREATE PROCEDURE [NPEFS].[NightlySummary] @FiscalYear INT, @MappingYear INT AS BEGIN INSERT INTO npefs.RoutineLog VALUES(GETDATE(),NULL, @FiscalYear, @MappingYear, &#39;Truncating Tracker&#39;) TRUNCATE TABLE npefs.Tracker --IF EXISTS (SELECT CONSTRAINT_NAME FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS WHERE CONSTRAINT_TYPE = &#39;PRIMARY KEY&#39; AND TABLE_SCHEMA = &#39;npefs&#39; AND TABLE_NAME = &#39;Tracker&#39; AND CONSTRAINT_NAME = &#39;PK_Nightly_Tracker&#39;) --BEGIN -- ALTER TABLE npefs.Tracker DROP CONSTRAINT PK_Nightly_Tracker --END EXEC [npefs].[NightlyTracker] @fiscalyear, @mappingyear EXEC [npefs].[NightlyForm9Aggregate] @fiscalyear, @mappingyear SELECT &#39;success&#39; AS EndResult ENDUSE [doe-form9-app-test-v0001-db] GO /****** Object: StoredProcedure [NPEFS].[NightlySummary] Script Date: 2/23/2024 1:23:28 PM ******/ SET ANSI_NULLS ON GO SET QUOTED_IDENTIFIER ON GO -- Author: Xxx -- Create date: 9/16/2023 -- Description: Rebuild all -- ============================================= CREATE PROCEDURE [NPEFS].[NightlySummary] @FiscalYear INT, @MappingYear INT AS BEGIN INSERT INTO npefs.RoutineLog VALUES(GETDATE(),NULL, @FiscalYear, @MappingYear, &#39;Truncating Tracker&#39;) TRUNCATE TABLE npefs.Tracker --IF EXISTS (SELECT CONSTRAINT_NAME FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS WHERE CONSTRAINT_TYPE = &#39;PRIMARY KEY&#39; AND TABLE_SCHEMA = &#39;npefs&#39; AND TABLE_NAME = &#39;Tracker&#39; AND CONSTRAINT_NAME = &#39;PK_Nightly_Tracker&#39;) --BEGIN -- ALTER TABLE npefs.Tracker DROP CONSTRAINT PK_Nightly_Tracker --END EXEC [npefs].[NightlyTracker] @fiscalyear, @mappingyear EXEC [npefs].[NightlyForm9Aggregate] @fiscalyear, @mappingyear SELECT &#39;success&#39; AS EndResult END",
  "prior_messages": []
}

full_response=''
with requests.post(url, json=test_tsql_summary_data, stream=True) as r:
    for chunk in r.iter_content(1024):  # or, for line in r.iter_lines():
        full_response = full_response + chunk.decode("utf-8")
        print(chunk)

print("=====================Stored proc - summarization response ====================")
print(full_response)
print("=====================Stored proc - summarization response ====================")



test_tsql_flowdiagram_data = {
 "modelId" : "gpt-4o",
  "max_tokens": 2000,
  "source": "TSQL",
  "target": "DIAGRAM",
  "chat_message": "USE [doe-form9-app-test-v0001-db] GO /****** Object: StoredProcedure [NPEFS].[NightlySummary] Script Date: 2/23/2024 1:23:28 PM ******/ SET ANSI_NULLS ON GO SET QUOTED_IDENTIFIER ON GO -- Author: Xxx -- Create date: 9/16/2023 -- Description: Rebuild all -- ============================================= CREATE PROCEDURE [NPEFS].[NightlySummary] @FiscalYear INT, @MappingYear INT AS BEGIN INSERT INTO npefs.RoutineLog VALUES(GETDATE(),NULL, @FiscalYear, @MappingYear, &#39;Truncating Tracker&#39;) TRUNCATE TABLE npefs.Tracker --IF EXISTS (SELECT CONSTRAINT_NAME FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS WHERE CONSTRAINT_TYPE = &#39;PRIMARY KEY&#39; AND TABLE_SCHEMA = &#39;npefs&#39; AND TABLE_NAME = &#39;Tracker&#39; AND CONSTRAINT_NAME = &#39;PK_Nightly_Tracker&#39;) --BEGIN -- ALTER TABLE npefs.Tracker DROP CONSTRAINT PK_Nightly_Tracker --END EXEC [npefs].[NightlyTracker] @fiscalyear, @mappingyear EXEC [npefs].[NightlyForm9Aggregate] @fiscalyear, @mappingyear SELECT &#39;success&#39; AS EndResult ENDUSE [doe-form9-app-test-v0001-db] GO /****** Object: StoredProcedure [NPEFS].[NightlySummary] Script Date: 2/23/2024 1:23:28 PM ******/ SET ANSI_NULLS ON GO SET QUOTED_IDENTIFIER ON GO -- Author: Xxx -- Create date: 9/16/2023 -- Description: Rebuild all -- ============================================= CREATE PROCEDURE [NPEFS].[NightlySummary] @FiscalYear INT, @MappingYear INT AS BEGIN INSERT INTO npefs.RoutineLog VALUES(GETDATE(),NULL, @FiscalYear, @MappingYear, &#39;Truncating Tracker&#39;) TRUNCATE TABLE npefs.Tracker --IF EXISTS (SELECT CONSTRAINT_NAME FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS WHERE CONSTRAINT_TYPE = &#39;PRIMARY KEY&#39; AND TABLE_SCHEMA = &#39;npefs&#39; AND TABLE_NAME = &#39;Tracker&#39; AND CONSTRAINT_NAME = &#39;PK_Nightly_Tracker&#39;) --BEGIN -- ALTER TABLE npefs.Tracker DROP CONSTRAINT PK_Nightly_Tracker --END EXEC [npefs].[NightlyTracker] @fiscalyear, @mappingyear EXEC [npefs].[NightlyForm9Aggregate] @fiscalyear, @mappingyear SELECT &#39;success&#39; AS EndResult END",
  "prior_messages": []
}



full_response=''
with requests.post(url, json=test_tsql_flowdiagram_data, stream=True) as r:
    for chunk in r.iter_content(1024):  # or, for line in r.iter_lines():
        full_response = full_response + chunk.decode("utf-8")
        print(chunk)
print("===================== stored proc - diagram ====================")
print(full_response)
print("===================== stored proc - diagram ====================")


test_tsql_java_data = {
 "modelId" : "gpt-4o",
  "max_tokens": 2000,
  "source": "TSQL",
  "target": "JAVA",
  "chat_message": "USE [doe-form9-app-test-v0001-db] GO /****** Object: StoredProcedure [NPEFS].[NightlySummary] Script Date: 2/23/2024 1:23:28 PM ******/ SET ANSI_NULLS ON GO SET QUOTED_IDENTIFIER ON GO -- Author: Xxx -- Create date: 9/16/2023 -- Description: Rebuild all -- ============================================= CREATE PROCEDURE [NPEFS].[NightlySummary] @FiscalYear INT, @MappingYear INT AS BEGIN INSERT INTO npefs.RoutineLog VALUES(GETDATE(),NULL, @FiscalYear, @MappingYear, &#39;Truncating Tracker&#39;) TRUNCATE TABLE npefs.Tracker --IF EXISTS (SELECT CONSTRAINT_NAME FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS WHERE CONSTRAINT_TYPE = &#39;PRIMARY KEY&#39; AND TABLE_SCHEMA = &#39;npefs&#39; AND TABLE_NAME = &#39;Tracker&#39; AND CONSTRAINT_NAME = &#39;PK_Nightly_Tracker&#39;) --BEGIN -- ALTER TABLE npefs.Tracker DROP CONSTRAINT PK_Nightly_Tracker --END EXEC [npefs].[NightlyTracker] @fiscalyear, @mappingyear EXEC [npefs].[NightlyForm9Aggregate] @fiscalyear, @mappingyear SELECT &#39;success&#39; AS EndResult ENDUSE [doe-form9-app-test-v0001-db] GO /****** Object: StoredProcedure [NPEFS].[NightlySummary] Script Date: 2/23/2024 1:23:28 PM ******/ SET ANSI_NULLS ON GO SET QUOTED_IDENTIFIER ON GO -- Author: Xxx -- Create date: 9/16/2023 -- Description: Rebuild all -- ============================================= CREATE PROCEDURE [NPEFS].[NightlySummary] @FiscalYear INT, @MappingYear INT AS BEGIN INSERT INTO npefs.RoutineLog VALUES(GETDATE(),NULL, @FiscalYear, @MappingYear, &#39;Truncating Tracker&#39;) TRUNCATE TABLE npefs.Tracker --IF EXISTS (SELECT CONSTRAINT_NAME FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS WHERE CONSTRAINT_TYPE = &#39;PRIMARY KEY&#39; AND TABLE_SCHEMA = &#39;npefs&#39; AND TABLE_NAME = &#39;Tracker&#39; AND CONSTRAINT_NAME = &#39;PK_Nightly_Tracker&#39;) --BEGIN -- ALTER TABLE npefs.Tracker DROP CONSTRAINT PK_Nightly_Tracker --END EXEC [npefs].[NightlyTracker] @fiscalyear, @mappingyear EXEC [npefs].[NightlyForm9Aggregate] @fiscalyear, @mappingyear SELECT &#39;success&#39; AS EndResult END",
  "prior_messages": []
}


with requests.post(url, json=test_tsql_java_data, stream=True) as r:
    for chunk in r.iter_content(1024):  # or, for line in r.iter_lines():
        full_response = full_response + chunk.decode("utf-8")
        print(chunk)

print("===================== stored proc - java ====================")
print(full_response)
print("===================== stored proc - java ====================")

