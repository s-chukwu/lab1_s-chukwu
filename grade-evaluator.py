import csv
import sys
import os

def load_csv_data():
    """Prompts for filename and loads data with smart header mapping."""
    filename = input("Enter the name of the CSV file to process: ").strip()

    if not os.path.exists(filename) or os.path.getsize(filename) == 0:
        print(f"Error: File '{filename}' is missing or empty.")
        sys.exit(1)

    assignments = []
    try:
        with open(filename, mode='r', encoding='utf-8-sig') as file:
            reader = csv.DictReader(file)

            # Map Spreadsheet Headers to internal keys
            raw = {h.strip().lower(): h for h in reader.fieldnames} if reader.fieldnames else {}
            map_key = lambda aliases: next((raw[a] for a in aliases if a in raw), None)

            h_assign = map_key(['assignment', 'task'])
            h_group = map_key(['group', 'category'])
            h_score = map_key(['score', 'grade (%)', 'grade'])
            h_weight = map_key(['weight'])

            if not all([h_assign, h_group, h_score, h_weight]):
                print("Error: CSV must have columns: Assignment, Category, Grade, and Weight.")
                sys.exit(1)

            for row in reader:
                if not any(row.values()): continue
                try:
                    assignments.append({
                        'name': row[h_assign].strip(),
                        'grp': row[h_group].strip().upper(),
                        'scr': float(row[h_score].strip().replace('%', '')),
                        'wgt': float(row[h_weight].strip())
                    })
                except (ValueError, TypeError):
                    continue

        return assignments
    except Exception as e:
        print(f"File Error: {e}"); sys.exit(1)

def evaluate_grades(data):
    """Calculates grades and displays the detailed Assignment Table."""
    f_weighted = 0.0
    s_weighted = 0.0
    f_w_sum = 0.0
    s_w_sum = 0.0
    failed_f = []

    # Print Header for the Table
    print(f"\n{'Assignment':<25} | {'Category':<8} | {'Grade %':<8} | {'Weight':<7} | {'Final Weight'}")
    print("-" * 75)

    # Process assignments and print rows
    for item in data:
        name, grp, score, weight = item['name'], item['grp'], item['scr'], item['wgt']
        final_w = (score / 100) * weight

        # Display the row
        print(f"{name:<25} | {grp:<8} | {score:<8.1f} | {weight:<7.1f} | {final_w:<12.2f}")

        if grp in ["FA", "FORMATIVE"]:
            f_w_sum += weight
            f_weighted += final_w
            if score < 50: failed_f.append(item)
        elif grp in ["SA", "SUMMATIVE"]:
            s_w_sum += weight
            s_weighted += final_w

    # Weight Validation
    if round(f_w_sum) != 60 or round(s_w_sum) != 40:
        print(f"\nWEIGHT ERROR: Formative total is {f_w_sum}, Summative is {s_w_sum}. Must be 60/40.")
        return

    # Final Calculations
    f_pct = (f_weighted / f_w_sum) * 100
    s_pct = (s_weighted / s_w_sum) * 100
    total_grade = f_weighted + s_weighted
    gpa = (total_grade / 100) * 5.0
    status = "PASSED" if f_pct >= 50 and s_pct >= 50 else "FAILED"

    # Final Summary (Matching Spreadsheet bottom rows)
    print("-" * 75)
    print(f"{'Formatives (60)':<56} | {f_weighted:.2f}")
    print(f"{'Summatives (40)':<56} | {s_weighted:.2f}")
    print(f"{'GPA':<56} | {gpa:.3f}")
    print("-" * 75)
    print(f"Status: {status}")

    # Resubmission Logic
    if failed_f:
        max_w = max(t['wgt'] for t in failed_f)
        res = [t['name'] for t in failed_f if t['wgt'] == max_w]
        print(f"Available for resubmission: {', '.join(res)}")
    else:
        print("Available for resubmission: None")

if __name__ == "__main__":
    course_data = load_csv_data()
    evaluate_grades(course_data)
