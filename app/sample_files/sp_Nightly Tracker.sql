USE [doe-form9-app-test-v0001-db]
GO

/****** Object:  StoredProcedure [NPEFS].[NightlyTracker]    Script Date: 3/26/2024 8:18:13 PM ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO




--[npefs].[NightlyTracker] 2022,2022
-- Author:		xxxxxxxxx
-- Create date: 1/4/2023
-- Description:	IAggregate all sections
--
-- =============================================
ALTER PROCEDURE [NPEFS].[NightlyTracker]
	@FiscalYear INT,
	@MappingYear INT
AS
BEGIN

DECLARE @RowCount INT = 6
DECLARE @RowIndex INT = 1

DECLARE @PeriodId1 INT = (SELECT FinancialPeriodId FROM [dbo].[FinancialPeriods] WHERE Year=@FiscalYear-1 AND Period=1)
DECLARE @PeriodId2 INT = (SELECT FinancialPeriodId FROM [dbo].[FinancialPeriods] WHERE Year=@FiscalYear AND Period=0)

PRINT @PeriodId1
PRINT @PeriodId2

--DELETE FROM npefs.Tracker WHERE FiscalYear=@FiscalYear
--TRUNCATE TABLE npefs.Tracker

INSERT INTO npefs.RoutineLog
VALUES(GETDATE(),@PeriodId1, @FiscalYear, @MappingYear, 'Create Tracker') 


WHILE @RowIndex <= @RowCount  		
BEGIN	
	INSERT INTO npefs.RoutineLog
	VALUES(GETDATE(),@PeriodId1, @FiscalYear, @MappingYear, 'TrSection' + CONVERT(VARCHAR,@RowIndex)) 


--	PRINT 'Section ' + CONVERT(VARCHAR,@RowIndex)

	--CREATE TRACKER
	EXEC [npefs].[CreateTrackerReportSimple] @FiscalYear, @MappingYear, @PeriodId1, @RowIndex
	EXEC [npefs].[CreateTrackerReportSimple] @FiscalYear, @MappingYear, @PeriodId2, @RowIndex

	SET @RowIndex += 1
END

INSERT INTO npefs.RoutineLog
VALUES(GETDATE(),@PeriodId1, @FiscalYear, @MappingYear, 'Create Tracker Completed') 

--PRINT 'Calculating Totals'
EXEC [npefs].[CalculateTrackerTotals] @FiscalYear, @PeriodId1
EXEC [npefs].[CalculateTrackerTotals] @FiscalYear, @PeriodId2


DELETE FROM [npefs].[CorpTransaction] WHERE FiscalYear=@FiscalYear AND MappingYear=@MappingYear AND FinancialPeriodId=@PeriodId1
DELETE FROM [npefs].[CorpTransaction] WHERE FiscalYear=@FiscalYear AND MappingYear=@MappingYear AND FinancialPeriodId=@PeriodId2


--CREATE AGGREGATION FOR CORPS/SCHOOLS
SET @RowIndex = 1
WHILE @RowIndex <= @RowCount  		
BEGIN	
	PRINT 'Section ' + CONVERT(VARCHAR,@RowIndex)

	--Run for Period 1
	EXEC [npefs].[RollUpSchoolCorp] @FiscalYear, @MappingYear, @PeriodId1, @RowIndex

	--Run for Period 2
	EXEC [npefs].[RollUpSchoolCorp] @FiscalYear, @MappingYear, @PeriodId2, @RowIndex
	SET @RowIndex += 1
END

PRINT 'Corp rollup complete'


SELECT 'success' AS EndResult

END
GO