USE [doe-form9-app-test-v0001-db]
GO

/****** Object:  StoredProcedure [NPEFS].[NightlySummary]    Script Date: 3/26/2024 8:17:33 PM ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO




-- Author:		xxxxxxxxxxxx
-- Create date: 9/16/2023
-- Description: Rebuild all

-- =============================================
ALTER PROCEDURE [NPEFS].[NightlySummary]
	@FiscalYear INT,
	@MappingYear INT
AS
BEGIN
INSERT INTO npefs.RoutineLog
VALUES(GETDATE(),NULL, @FiscalYear, @MappingYear, 'Truncating Tracker') 

TRUNCATE TABLE npefs.Tracker

--IF EXISTS (SELECT CONSTRAINT_NAME FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS WHERE CONSTRAINT_TYPE = 'PRIMARY KEY' AND TABLE_SCHEMA = 'npefs' AND TABLE_NAME = 'Tracker' AND CONSTRAINT_NAME = 'PK_Nightly_Tracker')
--BEGIN
--	ALTER TABLE npefs.Tracker DROP CONSTRAINT PK_Nightly_Tracker
--END

EXEC [npefs].[NightlyTracker] @fiscalyear, @mappingyear
EXEC [npefs].[NightlyForm9Aggregate] @fiscalyear, @mappingyear

SELECT 'success' AS EndResult

END

/****** Object:  StoredProcedure [npefs].[RollUpSchoolCorp]    Script Date: 10/12/2023 1:54:26 PM ******/
SET ANSI_NULLS ON


GO

