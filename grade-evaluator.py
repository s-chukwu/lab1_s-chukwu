import csv
import sys
import os

def load_csv_data():
    filename = input("Enter the name of the CSV file to process: ").strip()

    if not os.path.exists(filename) or os.path.getsize(filename) == 0:
        print(f"Error: File '{filename}' is missing or empty.")
        sys.exit(1)

    assignments = []
    try:
        with open(filename, mode='r', encoding='utf-8-sig') as file:
            reader = csv.DictReader(file)

            # Smart Header Mapping (Handles 'Category' vs 'Group' and 'Grade' vs 'Score')
            raw_headers = {h.strip().lower(): h for h in reader.fieldnames} if reader.fieldnames else {}

            # Map aliases
            map_key = lambda aliases: next((raw_headers[a] for a in aliases if a in raw_headers), None)

            h_assign = map_key(['assignment', 'task'])
            h_group = map_key(['group', 'category'])
            h_score = map_key(['score', 'grade (%)', 'grade'])
            h_weight = map_key(['weight'])

            if not all([h_assign, h_group, h_score, h_weight]):
                print("Error: CSV headers must include: Assignment, Group/Category, Score/Grade, and Weight.")
                sys.exit(1)

            for row in reader:
                if not any(row.values()): continue
                try:
                    assignments.append({
                        'assignment': row[h_assign].strip(),
                        'group': row[h_group].strip().upper(),
                        'score': float(row[h_score].strip().replace('%', '')),
                        'weight': float(row[h_weight].strip())
                    })
                except ValueError:
                    continue

        return assignments
    except Exception as e:
        print(f"File Error: {e}")
        sys.exit(1)

def evaluate_grades(data):
    f_weighted = 0.0
    s_weighted = 0.0
    f_w_sum = 0.0
    s_w_sum = 0.0
    failed_f = []

    for item in data:
        grp, score, weight = item['group'], item['score'], item['weight']

        if grp in ["FA", "FORMATIVE"]:
            f_w_sum += weight
            f_weighted += (score / 100) * weight
            if score < 50: failed_f.append(item)
        elif grp in ["SA", "SUMMATIVE"]:
            s_w_sum += weight
            s_weighted += (score / 100) * weight

    # Weight Integrity Check
    if round(f_w_sum) != 60 or round(s_w_sum) != 40:
        print(f"Weight Integrity Error: Formative total is {f_w_sum}, Summative is {s_w_sum}. Must be 60/40.")
        return

    # Percentages
    f_pct, s_pct = (f_weighted/f_w_sum)*100, (s_weighted/s_w_sum)*100
    total_grade = f_weighted + s_weighted
    gpa = (total_grade / 100) * 5.0
    status = "PASSED" if f_pct >= 50 and s_pct >= 50 else "FAILED"

    print(f"\n--- TRANSCRIPT RESULTS ---")
    print(f"Status:    {status}")
    print(f"GPA:       {gpa:.3f}")
    print(f"Final Grd: {total_grade:.2f}")
    print(f"Formative: {f_pct:.1f}% | Summative: {s_pct:.1f}%")

    if failed_f:
        max_w = max(t['weight'] for t in failed_f)
        res = [t['assignment'] for t in failed_f if t['weight'] == max_w]
        print(f"Available for resubmission: {', '.join(res)}")

if __name__ == "__main__":
    evaluate_grades(load_csv_data())
