$job = Invoke-RestMethod -Method Post -Uri "http://localhost:8082/crawl" -ContentType "application/json" -Body '{"source_ids":["vendor-directory","marketplace-feed"]}'
Invoke-RestMethod -Uri ("http://localhost:8082/jobs/{0}" -f $job.job_id) | ConvertTo-Json -Depth 8
