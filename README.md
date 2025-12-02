# Qase Results Migration

Sync test results between Qase projects using custom field mapping.

## Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Add your token to `.env`:
```
QASE_TOKEN=your_token_here
```

Get token from: https://app.qase.io/user/api/token

3. Run sync:
```bash
python sync_results.py \
  --source-project PB \
  --source-run 1 \
  --destination-project PA \
  --destination-run 1
```

## Options

- `--source-project` - Source project code
- `--source-run` - Source run ID  
- `--destination-project` - Destination project code
- `--destination-run` - Destination run ID
- `--dry-run` - Preview changes without applying them

## How it works

1. Fetches test cases from destination project
2. Builds mapping using custom field ID 12 (field value → case ID)
3. Fetches results from source run
4. Posts results to destination run using mapped case IDs

Copies these fields:
- Status
- Comment
- Duration
- Attachments

## Files

- `sync_results.py` - Main script
- `qase_client.py` - API client
- `case_mapper.py` - Mapping builder
- `requirements.txt` - Dependencies

## Troubleshooting

**"Project not found"** - Check project code and verify you have access

**"QASE_TOKEN not found"** - Create `.env` file with valid token

**No mappings** - Verify custom field ID 12 has values matching source case IDs

**Use `--dry-run` first** - To preview and verify mappings before syncing
