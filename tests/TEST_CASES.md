# Test cases (automated, run with unittest)

| No. | Requirement | Test |
|---|---|---|
| 1-2 | Register normal and emergency | test_priority_and_fifo |
| 3-4 | Consecutive tokens, daily reset | test_tokens_and_daily_reset |
| 5-7 | FIFO and emergency order | test_priority_and_fifo |
| 8 | Complete service | test_waiting_time_and_recall |
| 9 | Skip customer | test_skip_then_no_show |
| 10-11 | Recall, waiting time | test_waiting_time_and_recall |
| 12 | Daily statistics | test_daily_statistics |
| 13 | CSV export | test_csv_export |
| 14 | Records remain after restart | test_records_remain_after_restart |

Test 14 reopens the database in code. Also close and reopen the real app.
