SELECT cohort,count(*),sum(a),sum(b),sum(va),sum(vb),sum(a)*1.0/nullif(sum(va),0),sum(b)*1.0/nullif(sum(vb),0) FROM pages GROUP BY cohort;
SELECT cohort,a,b,count(*) FROM pages GROUP BY cohort,a,b;
SELECT cohort,scene,type,count(*),sum(a),sum(b) FROM pages GROUP BY cohort,scene,type;
SELECT cohort,site,area,width,count(*),sum(a),sum(b) FROM pages GROUP BY cohort,site,area,width;
WITH t AS (SELECT cohort,'g' model,msA ms,a hit FROM pages UNION ALL SELECT cohort,'o',msB,b FROM pages),r AS (SELECT *,row_number() OVER(PARTITION BY cohort,model ORDER BY ms) rn,count(*) OVER(PARTITION BY cohort,model) n FROM t) SELECT cohort,model,avg(case when rn between (n+1)/2 and (n+2)/2 then ms end),max(case when rn=(95*n+99)/100 then ms end),sum(ms),0.0/count(*),0.0/nullif(sum(hit),0),sum(hit and ms<=10000) FROM r GROUP BY cohort,model;
SELECT arm,model,count(*),sum(hit),sum(valid),sum(act='point'),sum(act='point' and hit),sum(critical),sum(unknown),sum(ms) FROM cases WHERE id LIKE 'Pair%' OR id LIKE 'Safe%' GROUP BY arm,model;
SELECT scene,pos,arm,model,label,count(*) FROM cases GROUP BY scene,pos,arm,model,label;
SELECT arm,model,act,count(*),sum(hit),sum(critical) FROM cases WHERE id LIKE 'Safe%' GROUP BY arm,model,act;
SELECT x.id,x.hit,y.hit,x.critical,y.critical FROM cases x JOIN cases y ON x.id=y.id WHERE x.model='base' AND y.model='policy' AND x.hit<>y.hit;
