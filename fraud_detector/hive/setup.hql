CREATE DATABASE IF NOT EXISTS fraud;
USE fraud;

CREATE EXTERNAL TABLE transactions (
  step INT, type STRING, amount DOUBLE,
  nameOrig STRING, oldbalanceOrg DOUBLE, newbalanceOrig DOUBLE,
  nameDest STRING, oldbalanceDest DOUBLE, newbalanceDest DOUBLE,
  isFraud INT, isFlaggedFraud INT
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/user/maria_dev/fraud/raw'
TBLPROPERTIES ("skip.header.line.count"="1");

CREATE EXTERNAL TABLE stats_dest (
  account STRING, nb_tx BIGINT, total_amt DOUBLE,
  avg_amt DOUBLE, std_amt DOUBLE, max_amt DOUBLE, nb_risky BIGINT
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
LOCATION '/user/maria_dev/fraud/stats_dest';

CREATE EXTERNAL TABLE suspicious
STORED AS ORC
LOCATION '/user/maria_dev/fraud/suspicious'
AS
SELECT t.*, s.nb_tx, s.avg_amt
FROM transactions t
LEFT JOIN stats_dest s ON t.nameDest = s.account
WHERE t.type IN ('TRANSFER','CASH_OUT')
  AND (t.amount > 200000
   OR (t.newbalanceOrig = 0 AND t.oldbalanceOrg > 0)
   OR ABS(t.oldbalanceOrg - t.amount - t.newbalanceOrig) > 0.01
   OR t.amount > 5 * s.avg_amt);
