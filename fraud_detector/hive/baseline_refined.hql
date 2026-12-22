USE fraud;
SELECT
  total_tc, total_fraud,
  r1, r1_tp, ROUND(r1_tp/r1,4) AS r1_precision, ROUND(r1_tp/total_fraud,4) AS r1_recall,
  r2, r2_tp, ROUND(r2_tp/r2,4) AS r2_precision, ROUND(r2_tp/total_fraud,4) AS r2_recall,
  r3, r3_tp, ROUND(r3_tp/r3,4) AS r3_precision, ROUND(r3_tp/total_fraud,4) AS r3_recall,
  r5, r5_tp, ROUND(r5_tp/r5,4) AS r5_precision, ROUND(r5_tp/total_fraud,4) AS r5_recall,
  r6, r6_tp, ROUND(r6_tp/r6,4) AS r6_precision, ROUND(r6_tp/total_fraud,4) AS r6_recall
FROM (
  SELECT
    COUNT(*) AS total_tc,
    SUM(isFraud) AS total_fraud,
    SUM(IF(amount > 200000,1,0)) AS r1,
    SUM(IF(amount > 200000 AND isFraud=1,1,0)) AS r1_tp,
    SUM(IF(newbalanceOrig=0 AND oldbalanceOrg>0,1,0)) AS r2,
    SUM(IF(newbalanceOrig=0 AND oldbalanceOrg>0 AND isFraud=1,1,0)) AS r2_tp,
    SUM(IF(ABS(oldbalanceOrg-amount-newbalanceOrig)>0.01,1,0)) AS r3,
    SUM(IF(ABS(oldbalanceOrg-amount-newbalanceOrig)>0.01 AND isFraud=1,1,0)) AS r3_tp,
    SUM(IF(oldbalanceOrg>0 AND newbalanceOrig=0 AND ABS(amount-oldbalanceOrg)<0.01,1,0)) AS r5,
    SUM(IF(oldbalanceOrg>0 AND newbalanceOrig=0 AND ABS(amount-oldbalanceOrg)<0.01 AND isFraud=1,1,0)) AS r5_tp,
    SUM(IF(oldbalanceOrg>0 AND newbalanceOrig=0 AND ABS(amount-oldbalanceOrg)<0.01 AND oldbalanceDest=0,1,0)) AS r6,
    SUM(IF(oldbalanceOrg>0 AND newbalanceOrig=0 AND ABS(amount-oldbalanceOrg)<0.01 AND oldbalanceDest=0 AND isFraud=1,1,0)) AS r6_tp
  FROM transactions
  WHERE type IN ('TRANSFER','CASH_OUT')
) s;
