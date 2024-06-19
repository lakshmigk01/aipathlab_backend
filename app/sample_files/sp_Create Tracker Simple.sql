USE [doe-form9-app-test-v0001-db]
GO

/****** Object:  StoredProcedure [NPEFS].[CreateTrackerReportSimple]    Script Date: 3/26/2024 8:20:54 PM ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO

 
 
-- =============================================
-- Author:		xxxxxxxxxxxx
-- create date: 1/12/2024
-- Description:	Create Tracker Report
--
-- =============================================
ALTER PROCEDURE [NPEFS].[CreateTrackerReportSimple]
	@FiscalYear INT,
	@MappingYear INT,
	@PeriodId INT,
	@SectionValue VARCHAR(1) = NULL
AS
BEGIN
--SIMPLE CASE Sections 1-6
 
DECLARE @description_id int
DECLARE @ItemCode varchar(5)
DECLARE @SectionValueForm9 varchar(5)
DECLARE @Subcategory VARCHAR(2)
DECLARE @CorpData TABLE (
		[FiscalYear] [int] NULL,
		[FinancialPeriodId] [int] NULL,
		[SchoolCorporationId] [int] NULL,
		[CorporationId] [int] NULL,
		[SchoolId] [varchar](10) NULL,
		[CorporationName] [varchar](100) NULL,
		[SectionValue] [varchar](1) NULL,
		[ItemCode] [varchar](50) NULL,
		[Amount] [decimal](18, 2) NULL,
		[AccountValue] [int] NULL,
		[AccountName] [varchar](100) NULL,
		[FinancialObjectValue] [int] NULL,
		[FinancialObjectName] [varchar](100) NULL,
		[FundValue] [int] NULL,
		[FundName] [varchar](100) NULL,
		[Subcategory] [varchar](2) NULL,
		[DateCreated] [date] NULL,
		[Account_GeneralFinancialAccountId] [INT] NULL,
		[FinancialObject_GeneralFinancialAccountId] [INT] NULL,
		[Fund_GeneralFinancialAccountId] [INT] NULL,
		[Form9SubmissionLineItemId] [INT] NULL
);
DECLARE @NestedSumTable TABLE (Id INT, ItemCode VARCHAR(5), ConditionIndex INT, amount DECIMAL(18,2))
 
DECLARE @descriptionTable TABLE (Id INT, descriptionId INT, ItemCode VARCHAR(5), sectionValueForm9 VARCHAR(1), Subcategory VARCHAR(2))
INSERT INTO @descriptionTable(Id, descriptionId, itemcode, sectionValueForm9, Subcategory)
SELECT ROW_NUMBER() OVER (ORDER BY (SELECT 100)), Id, ItemCode, SectionValueForm9, Subcategory 
FROM npefs.LineItemDescription 
WHERE FiscalYear = @MappingYear 
AND SectionValue = @SectionValue
AND (Calculated = 0 OR (ItemCode = Subtotal_to))
AND ItemCode IN (SELECT ItemCode FROM npefs.ChartOfAccounts WHERE FiscalYear=@MappingYear)
 
DECLARE @RowCount INT = (SELECT COUNT(Id) FROM @descriptionTable) 
DECLARE @RowIndex INT = 1
 
WHILE @RowIndex <= @RowCount  		
BEGIN
	--RESET totals for each ItemCode
	DELETE FROM @CorpData
	SELECT @itemcode=itemcode,@description_id=descriptionId,@SectionValueForm9=sectionValueForm9,@Subcategory=Subcategory
	FROM @descriptionTable WHERE id = @RowIndex
	--PRINT @itemcode
	--PRINT @description_id
	--PRINT @sectionvalueform9
	--Condition Index = 1 For Current Year 
	INSERT INTO @CorpData(
			[FiscalYear]
			,[FinancialPeriodId]
			,[SchoolCorporationId]
			,[SchoolId]
			,[SectionValue]
			,[ItemCode]
			,[Amount]
			,[AccountValue]
			,[FinancialObjectValue]
			,[FundValue]
			,[Subcategory]
			,[DateCreated]
			,[Account_GeneralFinancialAccountId]
			,[FinancialObject_GeneralFinancialAccountId]
			,[Fund_GeneralFinancialAccountId]
			,[Form9SubmissionLineItemId]
	)	
	SELECT 
			[FiscalYear]
			,[FinancialPeriodId]
			,[SchoolCorporationId]
			,[SchoolId]
			,@SectionValue
			,[ItemCode]
			,[Amount]
			,[AccountValue]
			,[FinancialObjectValue]
			,[FundValue]
			,[Subcategory]
			,GETDATE()
			,[Account_GeneralFinancialAccountId]
			,[FinancialObject_GeneralFinancialAccountId]
			,[Fund_GeneralFinancialAccountId]
			,[Form9SubmissionLineItemId]
	FROM [npefs].[ReturnTrackerInfoFromItemCode](@FiscalYear, @PeriodId, @MappingYear, @ItemCode, @SectionValueForm9, @Subcategory, 1, NULL) 
	--Condition Index = 2 For Current Year 
	IF EXISTS(SELECT Id FROM [npefs].[ChartOfAccounts] WHERE itemcode=@itemcode AND FiscalYear=@FiscalYear AND conditionindex=2)
	BEGIN
		INSERT INTO @CorpData(
				[FiscalYear]
				,[FinancialPeriodId]
				,[SchoolCorporationId]
				,[SchoolId]
				,[SectionValue]
				,[ItemCode]
				,[Amount]
				,[AccountValue]
				,[FinancialObjectValue]
				,[FundValue]
				,[Subcategory]
				,[DateCreated]
				,[Account_GeneralFinancialAccountId]
				,[FinancialObject_GeneralFinancialAccountId]
				,[Fund_GeneralFinancialAccountId]
				,[Form9SubmissionLineItemId]
		)	
		SELECT 
				[FiscalYear]
				,[FinancialPeriodId]
				,[SchoolCorporationId]
				,[SchoolId]
				,@SectionValue
				,[ItemCode]
				,[Amount]
				,[AccountValue]
				,[FinancialObjectValue]
				,[FundValue]
				,[Subcategory]
				,GETDATE()
				,[Account_GeneralFinancialAccountId]
				,[FinancialObject_GeneralFinancialAccountId]
				,[Fund_GeneralFinancialAccountId]
				,[Form9SubmissionLineItemId]
		FROM [npefs].[ReturnTrackerInfoFromItemCode](@FiscalYear, @PeriodId, @MappingYear, @ItemCode, @SectionValueForm9, @Subcategory, 2, NULL) 
	END
 
	INSERT INTO [npefs].[Tracker] (
			[FiscalYear]
			,[FinancialPeriodId]
			,[SchoolCorporationId]
			,[SchoolId]
			,[SectionValue]
			,[ItemCode]
			,[Amount]
			,[AccountValue]
			,[FinancialObjectValue]
			,[FundValue]
			,[Subcategory]
			,[DateCreated]
			,[Account_GeneralFinancialAccountId]
			,[FinancialObject_GeneralFinancialAccountId]
			,[Fund_GeneralFinancialAccountId]
			,[Form9SubmissionLineItemId]
	)
	SELECT  
			[FiscalYear]
			,[FinancialPeriodId]
			,[SchoolCorporationId]
			,[SchoolId]
			,@SectionValue
			,[ItemCode]
			,[Amount]
			,[AccountValue]
			,[FinancialObjectValue]
			,[FundValue]
			,[Subcategory]
			,GETDATE()
			,[Account_GeneralFinancialAccountId]
			,[FinancialObject_GeneralFinancialAccountId]
			,[Fund_GeneralFinancialAccountId]
			,[Form9SubmissionLineItemId]
	FROM @CorpData
	SET @RowIndex += 1;  
 
END
 
END
 

GO

