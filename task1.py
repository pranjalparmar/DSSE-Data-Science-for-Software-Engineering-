import re
from pydriller import Repository

# Point this to the folder you just created in Step 1
REPO_PATH = "./camel_local"
ISSUE_IDS = ['CAMEL-180', 'CAMEL-321', 'CAMEL-1818', 'CAMEL-3214', 'CAMEL-18065']

def main():
    patterns = [re.compile(rf'(?<![A-Z0-9]){re.escape(i)}(?![A-Z0-9])', re.IGNORECASE) for i in ISSUE_IDS]
    
    matched_hashes = []
    print("Step 1: Finding relevant commit hashes...")
    
    # We scan the local repo. This should be much faster.
    for commit in Repository(REPO_PATH).traverse_commits():
        if any(p.search(commit.msg) for p in patterns):
            matched_hashes.append(commit.hash)

    if not matched_hashes:
        print("No matches found.")
        return

    print(f"Step 2: Analyzing {len(matched_hashes)} commits for files and DMM...")

    global_unique_files = set()
    total_dmm = 0.0
    successful_count = 0

    # Only process the specific hashes found
    for commit in Repository(REPO_PATH, only_commits=matched_hashes).traverse_commits():
        try:
            # 1. Unique Files
            for mod in commit.modified_files:
                path = mod.new_path or mod.old_path
                if path:
                    global_unique_files.add(path)
            
            # 2. DMM Metrics (Handling None values)
            if commit.dmm_unit_complexity is not None:
                total_dmm += commit.dmm_unit_complexity
            
            successful_count += 1
            print(f"Processed: {commit.hash[:8]}")
            
        except Exception as e:
            print(f"Error analyzing {commit.hash[:8]}: {e}")

    # Final Calculations
    total_unique_files = len(global_unique_files)
    avg_files = total_unique_files / successful_count if successful_count > 0 else 0
    avg_dmm = total_dmm / successful_count if successful_count > 0 else 0

    print("\n" + "="*40)
    print(f"Total commits analyzed: {successful_count}")
    print(f"Average Number of files changed: {avg_files:.2f}")
    print(f"Average DMM metrics: {avg_dmm:.2f}")
    print("="*40)

if __name__ == "__main__":
    main()