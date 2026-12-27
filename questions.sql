-- Run with sqlite3 -header -column data/indus.sqlite < questions.sql
-- Material comparison, including groups where the sign is absent.
SELECT material,count(*) AS objects,count(s.code) AS with_700,
       round(100.0*count(s.code)/count(*),1) AS pct
FROM objects o LEFT JOIN object_signs s ON s.object_id=o.object_id AND s.code='700'
GROUP BY material ORDER BY objects DESC;

-- Compare like objects and collapse exact duplicates as a sensitivity check.
-- Keep every record on each object, ordered by source ID, in its text fingerprint.
WITH records AS (
  SELECT object_id,material,id,transcription,
    EXISTS(SELECT 1 FROM tokens t WHERE t.id=i.id AND t.code='700') AS hit
  FROM objects JOIN inscriptions i USING(object_id)
  WHERE site='Harappa' AND object_type='TAB:B'
  ORDER BY object_id,id
), bundles AS (
  SELECT object_id,material,group_concat(transcription,'|') AS bundle,max(hit) AS hit
  FROM records GROUP BY object_id,material
)
SELECT material,count(*) AS objects,sum(hit) AS hits,
       count(DISTINCT bundle) AS distinct_bundles,
       count(DISTINCT CASE WHEN hit THEN bundle END) AS distinct_hits
FROM bundles GROUP BY material ORDER BY objects DESC;

-- Inspect views without multiplying object counts.
SELECT cisi,material,id,transcription,
  (SELECT group_concat(path,' ') FROM images p WHERE p.object_id=o.object_id) AS views
FROM objects o JOIN inscriptions i USING(object_id)
WHERE site='Harappa' AND object_type='TAB:B' AND transcription LIKE '%700%'
AND EXISTS(SELECT 1 FROM images p WHERE p.object_id=o.object_id) LIMIT 5;

-- Frequent adjacent pairs, ignoring unknowns and never bridging a slash.
SELECT a.code,b.code,count(*) AS occurrences,count(DISTINCT i.object_id) AS objects
FROM tokens a JOIN tokens b ON b.id=a.id AND b.position=a.position+1 AND b.segment=a.segment
JOIN inscriptions i ON i.id=a.id
WHERE a.is_sign AND b.is_sign GROUP BY a.code,b.code ORDER BY objects DESC LIMIT 10;
