# riskreg — Risk Register CLI

A zero-dependency Python CLI that parses, scores, filters, and reports on structured risk registers written in Markdown table format.

## Quick Start

```
python riskreg.py <risk-register.md>
python riskreg.py <risk-register.md> --val     # Validate format
python riskreg.py <risk-register.md> --json    # JSON output
python riskreg.py <risk-register.md> --trend   # Track changes
```

## Features

- Parse Markdown risk tables (ID, description, category, probability, impact, status, mitigation)
- Auto-score: probability x impact, severity (cr/high/med/low)
- Sort by score descending
- Validate: missing fields, unknown values, duplicate IDs
- Trend analysis across document sections
- Export: JSON, CSV

## Scoring

Probability: 确定=5, 高=4, 中=3, 低=2
Impact: 高=5, 中=3, 低=1
Score = P x I. Severity: >=20 critical, >=12 high, >=6 medium, <6 low.

## Requirements

Python 3.6+. No external dependencies.
