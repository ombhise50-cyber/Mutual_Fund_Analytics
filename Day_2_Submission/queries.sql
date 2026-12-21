-- 1. Top 5 funds by AUM (scheme-level performance AUM)
SELECT f.scheme_name, p.aum_crore FROM fact_performance p JOIN dim_fund f USING(amfi_code) ORDER BY p.aum_crore DESC LIMIT 5;
-- 2. Average NAV per month
SELECT strftime('%Y-%m', date_key) AS month, ROUND(AVG(nav),4) AS avg_nav FROM fact_nav GROUP BY month ORDER BY month;
-- 3. SIP year-over-year growth in transaction value
WITH yearly AS (SELECT CAST(strftime('%Y',date_key) AS INTEGER) yr, SUM(amount_inr) sip_amount FROM fact_transactions WHERE transaction_type='SIP' GROUP BY yr) SELECT yr,sip_amount,LAG(sip_amount) OVER(ORDER BY yr) prior_year, ROUND(100.0*(sip_amount-LAG(sip_amount) OVER(ORDER BY yr))/NULLIF(LAG(sip_amount) OVER(ORDER BY yr),0),2) yoy_growth_pct FROM yearly;
-- 4. Transactions by state
SELECT state, COUNT(*) transaction_count, SUM(amount_inr) total_amount_inr FROM fact_transactions GROUP BY state ORDER BY transaction_count DESC;
-- 5. Funds with expense ratio below 1 percent
SELECT scheme_name, expense_ratio_pct FROM dim_fund WHERE expense_ratio_pct < 1 ORDER BY expense_ratio_pct;
-- 6. Transaction value by transaction type
SELECT transaction_type, COUNT(*) txn_count, SUM(amount_inr) total_amount_inr FROM fact_transactions GROUP BY transaction_type;
-- 7. Top 10 schemes by 3-year return
SELECT f.scheme_name,p.return_3yr_pct FROM fact_performance p JOIN dim_fund f USING(amfi_code) ORDER BY p.return_3yr_pct DESC LIMIT 10;
-- 8. Average expense ratio by category
SELECT category, ROUND(AVG(expense_ratio_pct),3) avg_expense_ratio_pct FROM dim_fund GROUP BY category ORDER BY avg_expense_ratio_pct;
-- 9. Monthly AUM trend by fund house
SELECT d.year,d.month,a.fund_house,SUM(a.aum_crore) aum_crore FROM fact_aum a JOIN dim_date d ON a.date_key=d.date_key GROUP BY d.year,d.month,a.fund_house ORDER BY d.year,d.month,a.fund_house;
-- 10. KYC status distribution
SELECT kyc_status,COUNT(*) investor_transactions FROM fact_transactions GROUP BY kyc_status ORDER BY investor_transactions DESC;
