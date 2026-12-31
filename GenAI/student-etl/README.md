# Student Data ETL Pipeline (n8n)

An n8n workflow that takes a messy `students.csv` from Google Drive, cleans it, and saves `students_clean.csv` back to Google Drive.

## Pipeline

```
Start -> Download students.csv -> Extract CSV rows -> Clean rows
      -> Keep enrolled with email -> Remove duplicate emails
      -> Convert to CSV -> Upload students_clean.csv
```

## My rules

- **Clean:** trim extra spaces, names and courses in Title Case, emails and status in lowercase.
- **Filter:** keep a row only if status is `enrolled` AND email is not empty.
- **Duplicate:** the same email means the same student. Names are not used, because two different students can share a name (Priya Raman vs Priya Venkat).

## Result

| Step | Rows |
|---|---|
| students.csv | 18 in |
| Filter (not enrolled or no email) | 6 removed |
| Remove duplicate emails | 3 removed |
| students_clean.csv | **9 out** |

## Files

- `students.csv`: messy input
- `students_clean.csv`: cleaned output
- `student_etl_workflow.json`: import into n8n (Workflows > Import from File)
