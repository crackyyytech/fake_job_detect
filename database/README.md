# Database Directory

This directory contains the SQLite database for storing scan results and statistics.

## Database File

- `database.db` - SQLite database (auto-created on first run)

## Schema

### Table: scans

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key (auto-increment) |
| job_text | TEXT | Job description text (truncated to 500 chars) |
| prediction | TEXT | Prediction result (FAKE JOB, REAL JOB, SUSPICIOUS) |
| probability | REAL | Fraud probability (0-100) |
| risk_level | TEXT | Risk level (SAFE, SUSPICIOUS, HIGH SCAM RISK) |
| timestamp | DATETIME | Scan timestamp (auto-generated) |

## Initialization

The database is automatically initialized when you run the Flask application:

```bash
python backend/app.py
```

## Queries

### View all scans
```sql
SELECT * FROM scans ORDER BY timestamp DESC;
```

### Count by prediction
```sql
SELECT prediction, COUNT(*) as count 
FROM scans 
GROUP BY prediction;
```

### Average fraud probability
```sql
SELECT AVG(probability) as avg_probability 
FROM scans;
```

### Recent scans
```sql
SELECT * FROM scans 
ORDER BY timestamp DESC 
LIMIT 10;
```

## Management

### View database
```bash
sqlite3 database/database.db
.tables
.schema scans
SELECT * FROM scans LIMIT 5;
.quit
```

### Backup database
```bash
cp database/database.db database/database_backup_$(date +%Y%m%d).db
```

### Reset database
```bash
rm database/database.db
# Restart Flask app to recreate
```

### Export data
```bash
sqlite3 database/database.db
.mode csv
.output scans_export.csv
SELECT * FROM scans;
.quit
```

## Size Management

The database will grow over time. To manage size:

1. Archive old records:
```sql
DELETE FROM scans WHERE timestamp < date('now', '-30 days');
```

2. Vacuum database:
```sql
VACUUM;
```

## Production Considerations

For production deployment:

1. Use PostgreSQL or MySQL instead of SQLite
2. Implement connection pooling
3. Add indexes for better performance
4. Set up regular backups
5. Monitor database size

## Migration to PostgreSQL

To migrate to PostgreSQL:

1. Install psycopg2:
```bash
pip install psycopg2-binary
```

2. Update connection string in `backend/app.py`:
```python
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://user:pass@localhost/dbname')
```

3. Update database operations to use SQLAlchemy

## Security

- Database file permissions: 600 (read/write for owner only)
- No sensitive data stored
- Regular backups
- Sanitize inputs to prevent SQL injection

## Performance

- SQLite is suitable for low-to-medium traffic
- For high traffic, use PostgreSQL or MySQL
- Add indexes on frequently queried columns
- Use connection pooling

## Monitoring

Monitor:
- Database size
- Query performance
- Number of records
- Disk space

## Troubleshooting

### Database locked
- Close other connections
- Restart application
- Check file permissions

### Corruption
- Restore from backup
- Run integrity check:
```bash
sqlite3 database/database.db "PRAGMA integrity_check;"
```

### Performance issues
- Add indexes
- Vacuum database
- Archive old data
- Consider migration to PostgreSQL

## Tools

Recommended SQLite tools:
- DB Browser for SQLite (GUI)
- sqlite3 CLI
- SQLiteStudio
- DBeaver

## Backup Strategy

Implement regular backups:

```bash
# Daily backup script
#!/bin/bash
DATE=$(date +%Y%m%d)
cp database/database.db backups/database_$DATE.db
# Keep only last 7 days
find backups/ -name "database_*.db" -mtime +7 -delete
```

## Data Privacy

- No personal information stored
- Job text truncated to 500 characters
- Comply with data protection regulations
- Implement data retention policy
