"""
test_audit.py
測試 audit_engine.py 對 fake_data.csv 的檢核結果
"""
import csv
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR / "backend") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "backend"))

from audit_engine import run_audit, get_audit_summary

def load_csv(filepath=ROOT_DIR / 'data' / 'fake_data.csv'):
    records = []
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        headers = next(reader)
        for idx, row in enumerate(reader, start=1):
            if not row:
                continue
            # 欄位映射
            # ['申請機關單位', '職稱', '人員區分', '姓名', '身分證字號', '身腔調別', '編號', '級別', '編號', '獎勵金額', '預算年度', '認證年度', '登載日期', '測驗日期', '備註']
            rec = {
                "id": idx,
                "申請機關單位": row[0] if len(row) > 0 else "",
                "職稱": row[1] if len(row) > 1 else "",
                "人員區分": row[2] if len(row) > 2 else "",
                "姓名": row[3] if len(row) > 3 else "",
                "身分證字號": row[4] if len(row) > 4 else "",
                "身腔調別": row[5] if len(row) > 5 else "",
                "腔調編號": row[6] if len(row) > 6 else "",
                "級別": row[7] if len(row) > 7 else "",
                "級別編號": row[8] if len(row) > 8 else "",
                "獎勵金額": row[9] if len(row) > 9 else "0",
                "預算年度": row[10] if len(row) > 10 else "",
                "認證年度": row[11] if len(row) > 11 else "",
                "登載日期": row[12] if len(row) > 12 else "",
                "測驗日期": row[13] if len(row) > 13 else "",
                "備註": row[14] if len(row) > 14 else ""
            }
            records.append(rec)
    return records

def test():
    records = load_csv()
    print(f"載入 {len(records)} 筆資料...")
    audited = run_audit(records)
    summary = get_audit_summary(audited)
    print("=== 稽核概要統計 ===")
    for k, v in summary.items():
        print(f"  {k}: {v}")

    print("\n=== 異常資料詳細明細 ===")
    found_cases = {}
    for r in audited:
        audit = r["audit"]
        if audit["has_issues"]:
            name = r["姓名"]
            found_cases[name] = [iss["title"] for iss in audit["issues"]]
            print(f"ID #{r['id']} {r['姓名']} ({r['身分證字號']}) - {r['申請機關單位']} - {r['身腔調別']} {r['級別']}:")
            for iss in audit["issues"]:
                print(f"   [{iss['severity'].upper()}] {iss['title']}: {iss['message']} (關聯: {iss.get('related_ids')})")

    # 驗證七大典型案例
    assert "彭家豪" in found_cases, "未抓出 彭家豪（重複申請）"
    assert "溫淑芬" in found_cases, "未抓出 溫淑芬（重複申請）"
    assert "鍾志偉" in found_cases, "未抓出 鍾志偉（高級後低級）"
    assert "范姜玉珠" in found_cases, "未抓出 范姜玉珠（高級後低級）"
    assert "羅仕榮" in found_cases, "未抓出 羅仕榮（金額異常）"
    assert "邱冠宇" in found_cases, "未抓出 邱冠宇（身分證號異常）"
    assert "葉佩珊" in found_cases, "未抓出 葉佩珊（時序異常）"
    print("\n✅ 所有預期異常案例皆 100% 精準捕捉成功！")

if __name__ == '__main__':
    test()
