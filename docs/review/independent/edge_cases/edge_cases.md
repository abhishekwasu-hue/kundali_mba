# Edge cases

## API

| case | status | reply |
|---|---|---|
| impossible date 31-02-2000 | 422 | {"detail":[{"type":"date_from_datetime_parsing","loc":["body","birth","birth_date"],"msg":"Input should be a valid date or datetime, day value is outside expected range","input":"2000-02-31","ctx":{"error":"day value is outside expected range"}}]} |
| latitude 999 (invalid place) | 422 | {"detail":[{"type":"less_than_equal","loc":["body","birth","latitude"],"msg":"Input should be less than or equal to 66.5","input":999,"ctx":{"le":66.5}}]} |
| no coordinates | 422 | {"detail":[{"type":"float_type","loc":["body","birth","latitude"],"msg":"Input should be a valid number","input":null},{"type":"float_type","loc":["body","birth","longitude"],"msg":"Input should be a valid number","input":null}]} |
| place beyond 66.5 degrees | 422 | {"detail":[{"type":"less_than_equal","loc":["body","birth","latitude"],"msg":"Input should be less than or equal to 66.5","input":78.2,"ctx":{"le":66.5}}]} |
| made-up place name with valid coordinates | 202 | {"id":"0c9ce08aa99ff6fb591aadecf2fc09e8","status":"queued"} |
| empty place name | 202 | {"id":"8bc3bfe242be1128fc948d0eeb460350","status":"queued"} |
| future date | 422 | {"detail":[{"type":"value_error","loc":["body","birth","birth_date"],"msg":"Value error, birth date is in the future","input":"2030-01-01","ctx":{"error":{}}}]} |
| year 1700 | 422 | {"detail":"date_out_of_range"} |
| place search 'Zzzxqwv' | 200 | {"results":[]} |
