SELECT track, MIN(date) AS entry, MAX(date) AS last_seen, COUNT(*) AS days, MIN(position) AS peak FROM chart GROUP BY track ORDER BY days DESC;
SELECT stage, COUNT(*) AS observations, AVG(popularity) AS avg_popularity FROM chart GROUP BY stage;
SELECT album_type, AVG(days) AS mean_days FROM (SELECT track, MIN(album_type) AS album_type, COUNT(*) AS days FROM chart GROUP BY track) GROUP BY album_type;
