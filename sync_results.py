import argparse
import sys
import os
from dotenv import load_dotenv
from qase_client import QaseClient
from case_mapper import build_case_mapping

# Load environment variables from .env
load_dotenv()


# ----------------------------------------------------------------------
# Main sync function
# ----------------------------------------------------------------------
def sync_results(
    api_token,
    source_project, source_run,
    destination_project, destination_run,
    dry_run=False
):
    # Link_ID custom field ID
    LINK_FIELD_ID = 12
    
    client = QaseClient(api_token)

    print("🔍 Fetching destination project cases (with mapping field)…")
    destination_cases = client.get_cases(destination_project)

    print(f"🔗 Using custom field ID: {LINK_FIELD_ID}")
    print(f"   Building mapping…")
    mapping, unmapped = build_case_mapping(destination_cases, LINK_FIELD_ID)

    if unmapped:
        print(f"⚠️ WARNING: {len(unmapped)} cases in destination project missing mapping.")
        print("   These tests will NOT receive synced results.")

    print("📦 Fetching results from source project run…")
    source_results = client.get_run_results(source_project, source_run)
    print(f"   Found {len(source_results)} results to process.")

    print("\n🚀 Starting sync…\n")

    synced = 0
    skipped = 0
    failed = 0

    for result in source_results:
        source_case_id = str(result["case_id"])
        status = result.get("status", "invalid")
        comment = result.get("comment", "")
        time_spent = result.get("time")
        attachments = result.get("attachments", [])

        if source_case_id not in mapping:
            print(f"⚠️ No mapping found for source case_id={source_case_id}. Skipping.")
            skipped += 1
            continue

        destination_case_id = mapping[source_case_id]

        print(f"➡️  Copying {source_case_id} → {destination_case_id} with status={status}")

        if dry_run:
            print("   (dry run → NOT sent)")
            continue

        try:
            client.post_result(
                destination_project,
                destination_run,
                destination_case_id,
                status,
                comment,
                time_spent=time_spent,
                attachments=attachments
            )
            synced += 1
        except Exception as e:
            print(f"❌ Failed to sync case {destination_case_id}: {e}")
            failed += 1

    print("\n🎉 Sync complete!")
    print(f"   ✔ Synced: {synced}")
    print(f"   ➖ Skipped (no mapping): {skipped}")
    print(f"   ❌ Failed: {failed}")


# ----------------------------------------------------------------------
# Command Line Interface
# ----------------------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sync Qase test results between projects")

    parser.add_argument("--source-project", required=True, help="Source project code")
    parser.add_argument("--source-run", type=int, required=True, help="Source run ID")
    parser.add_argument("--destination-project", required=True, help="Destination project code")
    parser.add_argument("--destination-run", type=int, required=True, help="Destination run ID")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing results")

    args = parser.parse_args()

    # Load token from environment
    api_token = os.getenv("QASE_TOKEN")
    if not api_token:
        print("❌ Error: QASE_TOKEN not found in .env file")
        sys.exit(1)

    # Validate token format
    if not api_token or len(api_token.strip()) == 0:
        print("❌ Error: QASE_TOKEN is empty")
        sys.exit(1)

    print(f"✓ Token loaded from .env (length: {len(api_token)})")
    print(f"ℹ Using projects: {args.source_project} → {args.destination_project}")
    print(f"ℹ Using runs: {args.source_run} → {args.destination_run}\n")

    try:
        sync_results(
            api_token=api_token,
            source_project=args.source_project,
            source_run=args.source_run,
            destination_project=args.destination_project,
            destination_run=args.destination_run,
            dry_run=args.dry_run
        )
    except Exception as e:
        print(f"\n❌ Fatal Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)