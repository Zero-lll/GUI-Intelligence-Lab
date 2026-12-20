-- 01 总体及有效输出准确率
SELECT cohort,model,count(*) n,sum(hit) hits,sum(valid) valid,avg(hit) accuracy,1.0*sum(hit)/nullif(sum(valid),0) conditional FROM predictions GROUP BY cohort,model;
-- 02 业务来源
SELECT cohort,model,scene,sum(hit),count(*) FROM predictions GROUP BY cohort,model,scene;
-- 03 控件类型
SELECT cohort,model,kind,sum(hit),count(*) FROM predictions GROUP BY cohort,model,kind;
-- 04 面积
SELECT cohort,model,area,sum(hit),count(*) FROM predictions GROUP BY cohort,model,area;
-- 05 文字密度
SELECT cohort,model,density,sum(hit),count(*) FROM predictions GROUP BY cohort,model,density;
-- 06 错误分布
SELECT cohort,model,label,count(*) FROM predictions WHERE hit=0 GROUP BY cohort,model,label ORDER BY 4 DESC;
-- 07 每对模型的共同和独有错误
SELECT a.cohort,a.model,b.model,a.hit,b.hit,count(*),group_concat(a.id) FROM predictions a JOIN predictions b ON a.id=b.id AND a.cohort=b.cohort AND a.model<b.model GROUP BY a.cohort,a.model,b.model,a.hit,b.hit;
-- 08 混合回放相对原方法的净新增
SELECT a.cohort,b.model,sum(a.hit-b.hit) delta,sum(a.hit>b.hit) gains,sum(a.hit<b.hit) losses FROM predictions a JOIN predictions b USING(cohort,id) WHERE a.model='Hybrid' AND b.model!='Hybrid' GROUP BY a.cohort,b.model;
-- 09 P50 与最近秩 P95
WITH ranked AS (SELECT *,row_number() over(partition by cohort,model order by ms) rn,count(*) over(partition by cohort,model) n FROM predictions WHERE replay=0 AND ms IS NOT NULL) SELECT cohort,model,avg(case when rn in ((n+1)/2,(n+2)/2) then ms end),max(case when rn=(95*n+99)/100 then ms end) FROM ranked GROUP BY cohort,model;
-- 10 业务风险，仅有标注的受控图
SELECT cohort,model,sum(critical),sum(risk),sum(risk*valid),1.0*sum(critical)/nullif(sum(risk),0) FROM predictions GROUP BY cohort,model;
-- 11 API 费用分与单位成功任务成本
SELECT cohort,model,sum(cost),sum(hit),1.0*sum(cost)/nullif(sum(hit),0) FROM predictions GROUP BY cohort,model;
-- 12 提示与模式
SELECT cohort,model,prompt,mode,sum(hit),count(*) FROM predictions GROUP BY cohort,model,prompt,mode;
-- 13 同一受控页面内配对
SELECT capability,sum(plain),sum(dom),sum(dom>plain),sum(dom<plain),count(*) FROM questions GROUP BY capability;
