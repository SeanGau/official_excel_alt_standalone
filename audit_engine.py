"""
audit_engine.py
客語能力認證獎勵金專用稽核比對引擎
包含：
1. 疑似重複申請檢核 (同腔調同級別重複請領 / 同年度跨機關重複送件)
2. 高級後申請低級檢核 (降級違規申請)
3. 獎勵金額檢核 (對照公教人員/民眾 vs 學生標準表)
4. 身分證字號檢核碼驗證 (中華民國身分證格式)
5. 時序邏輯檢核 (登載日期早於測驗日期)
"""

from typing import List, Dict, Any
from datetime import datetime

# 級別權重 (數值越大代表級別越高)
LEVEL_RANK = {
    '基礎級': 1,
    '初級': 2,
    '中級': 3,
    '中高級': 4,
    '高級': 5
}

# 獎勵金標準對照表
REWARDS_PUBLIC_CITIZEN = {
    '基礎級': 800,
    '初級': 1800,
    '中級': 2800,
    '中高級': 3800,
    '高級': 10000
}

REWARDS_STUDENT = {
    '基礎級': 1000,
    '初級': 2000,
    '中級': 3000,
    '中高級': 4000,
    '高級': 10000
}

# 身分證字號首字母代碼對照表
TW_ID_LETTER_MAP = {
    'A': 10, 'B': 11, 'C': 12, 'D': 13, 'E': 14, 'F': 15, 'G': 16, 'H': 17,
    'I': 34, 'J': 18, 'K': 19, 'L': 20, 'M': 21, 'N': 22, 'O': 35, 'P': 23,
    'Q': 24, 'R': 25, 'S': 26, 'T': 27, 'U': 28, 'V': 29, 'W': 32, 'X': 30,
    'Y': 31, 'Z': 33
}


def validate_tw_id(id_str: str) -> bool:
    """
    驗證中華民國身分證字號格式與檢核碼
    """
    if not id_str or not isinstance(id_str, str):
        return False
    id_clean = id_str.strip().upper()
    if len(id_clean) != 10:
        return False
    
    first_char = id_clean[0]
    if first_char not in TW_ID_LETTER_MAP:
        return False
    
    if id_clean[1] not in ('1', '2', '8', '9'):  # 一般 1, 2，外僑居留或特殊新式碼包含 8, 9
        return False
    
    if not id_clean[2:].isdigit():
        return False
    
    n = TW_ID_LETTER_MAP[first_char]
    n1 = n // 10
    n2 = n % 10
    
    digits = [int(ch) for ch in id_clean[1:]]
    weights = [8, 7, 6, 5, 4, 3, 2, 1]
    
    checksum = n1 * 1 + n2 * 9 + sum(d * w for d, w in zip(digits[:8], weights))
    check_digit = (10 - (checksum % 10)) % 10
    
    return check_digit == digits[8]


def parse_date_str(date_str: str):
    """
    解析 YYYY/MM/DD 或 YYYY-MM-DD 日期字串為 datetime
    """
    if not date_str or not isinstance(date_str, str):
        return None
    d_clean = date_str.strip().replace('-', '/')
    for fmt in ('%Y/%m/%d', '%Y/%m/%d %H:%M:%S', '%Y/%m'):
        try:
            return datetime.strptime(d_clean, fmt)
        except ValueError:
            pass
    return None


def get_expected_reward(category: str, level: str) -> int:
    """
    取得標準獎勵金金額
    """
    cat_clean = (category or '').strip()
    lvl_clean = (level or '').strip()
    if cat_clean == '學生':
        return REWARDS_STUDENT.get(lvl_clean, 0)
    else:
        return REWARDS_PUBLIC_CITIZEN.get(lvl_clean, 0)


def run_audit(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    對所有紀錄執行完整稽核分析，為每筆紀錄附加 audit 欄位。
    """
    # 初始化 audit 欄位
    for rec in records:
        rec["audit"] = {
            "status": "normal",
            "has_issues": False,
            "is_duplicate": False,
            "is_downgrade": False,
            "is_amount_error": False,
            "is_id_error": False,
            "is_date_error": False,
            "issues": []
        }

    # 1. 單筆獨立稽核：身分證格式、金額檢核、時序邏輯檢核
    for rec in records:
        rec_id = rec.get("id")
        id_card = str(rec.get("身分證字號") or "").strip()
        category = str(rec.get("人員區分") or "").strip()
        level = str(rec.get("級別") or "").strip()
        try:
            reward = int(float(rec.get("獎勵金額") or 0))
        except (ValueError, TypeError):
            reward = 0
            
        exam_date_str = str(rec.get("測驗日期") or "").strip()
        log_date_str = str(rec.get("登載日期") or "").strip()

        # 1.1 身分證驗證
        if not validate_tw_id(id_card):
            rec["audit"]["is_id_error"] = True
            rec["audit"]["issues"].append({
                "type": "id_card",
                "severity": "error",
                "title": "身分證號檢核異常",
                "message": f"身分證字號 [{id_card}] 不符合中華民國檢核碼演算規則。",
                "related_ids": []
            })

        # 1.2 金額核對
        expected_reward = get_expected_reward(category, level)
        if expected_reward > 0 and reward != expected_reward:
            rec["audit"]["is_amount_error"] = True
            rec["audit"]["issues"].append({
                "type": "amount",
                "severity": "warning",
                "title": "獎勵金額不符標準",
                "message": f"身分 [{category}] 報考 [{level}] 標準獎勵金應為 NT${expected_reward:,}，實際填報為 NT${reward:,}。",
                "related_ids": []
            })

        # 1.3 時序邏輯核對
        exam_dt = parse_date_str(exam_date_str)
        log_dt = parse_date_str(log_date_str)
        if exam_dt and log_dt and log_dt < exam_dt:
            rec["audit"]["is_date_error"] = True
            rec["audit"]["issues"].append({
                "type": "date_logic",
                "severity": "error",
                "title": "時序邏輯異常",
                "message": f"登載日期 ({log_date_str}) 早於測驗日期 ({exam_date_str})，不合常理。",
                "related_ids": []
            })

    # 2. 跨紀錄關聯稽核（依身分證字號分組）
    person_groups: Dict[str, List[Dict[str, Any]]] = {}
    for rec in records:
        id_card = str(rec.get("身分證字號") or "").strip().upper()
        if not id_card:
            continue
        person_groups.setdefault(id_card, []).append(rec)

    for id_card, group in person_groups.items():
        if len(group) < 2:
            continue

        # 2.1 疑似重複申請稽核
        # 規則 A: 同腔調 + 同級別 重複申請 (無論同年度或跨年度)
        # 規則 B: 同年度同測驗，跨機關重複送件
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                r1 = group[i]
                r2 = group[j]

                d1 = str(r1.get("身腔調別") or "").strip()
                d2 = str(r2.get("身腔調別") or "").strip()
                l1 = str(r1.get("級別") or "").strip()
                l2 = str(r2.get("級別") or "").strip()
                y1 = str(r1.get("認證年度") or r1.get("預算年度") or "").strip()
                y2 = str(r2.get("認證年度") or r2.get("預算年度") or "").strip()
                ag1 = str(r1.get("申請機關單位") or "").strip()
                ag2 = str(r2.get("申請機關單位") or "").strip()

                is_dup = False
                dup_reason = ""
                dup_reason_rev = ""

                # 情境 1: 同腔調且同級別 (例如溫淑芬 112竹北 四縣中級 vs 113竹北 四縣中級)
                if d1 and d2 and d1 == d2 and l1 and l2 and l1 == l2:
                    is_dup = True
                    if y1 == y2 and ag1 != ag2:
                        dup_reason = f"與第 #{r2.get('id')} 筆 ({ag2}, {y2}年度) 衝突：同年度跨機關重複送件請領【{d1} {l1}】獎勵金！"
                        dup_reason_rev = f"與第 #{r1.get('id')} 筆 ({ag1}, {y1}年度) 衝突：同年度跨機關重複送件請領【{d1} {l1}】獎勵金！"
                    elif y1 != y2:
                        dup_reason = f"與第 #{r2.get('id')} 筆 ({ag2}, {y2}年度) 衝突：跨年度重複請領相同【{d1} {l1}】獎勵金！"
                        dup_reason_rev = f"與第 #{r1.get('id')} 筆 ({ag1}, {y1}年度) 衝突：跨年度重複請領相同【{d1} {l1}】獎勵金！"
                    else:
                        dup_reason = f"與第 #{r2.get('id')} 筆 ({ag2}) 衝突：重複送件請領相同【{d1} {l1}】獎勵金！"
                        dup_reason_rev = f"與第 #{r1.get('id')} 筆 ({ag1}) 衝突：重複送件請領相同【{d1} {l1}】獎勵金！"
                
                # 情境 2: 同年度同測驗日期跨機關重複請領同級別
                elif y1 and y2 and y1 == y2 and l1 and l2 and l1 == l2:
                    is_dup = True
                    dup_reason = f"與第 #{r2.get('id')} 筆 ({ag2}) 衝突：同年度重複請領【{l1}】獎勵金！"
                    dup_reason_rev = f"與第 #{r1.get('id')} 筆 ({ag1}) 衝突：同年度重複請領【{l1}】獎勵金！"

                if is_dup:
                    # 標註 r1
                    r1["audit"]["is_duplicate"] = True
                    r1["audit"]["issues"].append({
                        "type": "duplicate",
                        "severity": "error",
                        "title": "🚨 疑似重複申請獎勵金",
                        "message": dup_reason,
                        "related_ids": [r2.get("id")]
                    })
                    # 標註 r2
                    r2["audit"]["is_duplicate"] = True
                    r2["audit"]["issues"].append({
                        "type": "duplicate",
                        "severity": "error",
                        "title": "🚨 疑似重複申請獎勵金",
                        "message": dup_reason_rev,
                        "related_ids": [r1.get("id")]
                    })

        # 2.2 高級後申請低級 (降級申請) 稽核
        def get_sort_key(item):
            try:
                y = int(item.get("認證年度") or item.get("預算年度") or 0)
            except (ValueError, TypeError):
                y = 0
            ed = parse_date_str(item.get("測驗日期") or "")
            ld = parse_date_str(item.get("登載日期") or "")
            t = ed or ld or datetime(year=1911 + y if y < 200 else y, month=1, day=1)
            return (y, t, item.get("id", 0))

        sorted_group = sorted(group, key=get_sort_key)

        for idx in range(len(sorted_group)):
            curr_rec = sorted_group[idx]
            curr_lvl = str(curr_rec.get("級別") or "").strip()
            curr_rank = LEVEL_RANK.get(curr_lvl, 0)
            if curr_rank == 0:
                continue

            for prev_idx in range(idx):
                prev_rec = sorted_group[prev_idx]
                prev_lvl = str(prev_rec.get("級別") or "").strip()
                prev_rank = LEVEL_RANK.get(prev_lvl, 0)

                if prev_rank > curr_rank:
                    # 發生降級！
                    prev_y = prev_rec.get("認證年度") or prev_rec.get("預算年度") or ""
                    prev_ag = prev_rec.get("申請機關單位") or ""
                    curr_y = curr_rec.get("認證年度") or curr_rec.get("預算年度") or ""

                    curr_rec["audit"]["is_downgrade"] = True
                    curr_rec["audit"]["issues"].append({
                        "type": "downgrade",
                        "severity": "error",
                        "title": "⚠️ 高級後申請低級（降級違規）",
                        "message": (
                            f"申請人先前已於第 #{prev_rec.get('id')} 筆 ({prev_ag}, {prev_y}年度) "
                            f"取得/申領較高級別【{prev_lvl}】，後續又於 {curr_y}年度申領較低級別【{curr_lvl}】，"
                            f"違反「取得較高級別後不得再申請次級別獎勵」之要點規定！"
                        ),
                        "related_ids": [prev_rec.get("id")]
                    })
                    
                    prev_rec["audit"]["issues"].append({
                        "type": "downgrade_reference",
                        "severity": "warning",
                        "title": "📌 曾取得高級之參照紀錄",
                        "message": f"此筆【{prev_lvl}】為後續第 #{curr_rec.get('id')} 筆違規申請低級【{curr_lvl}】之比對基準案件。",
                        "related_ids": [curr_rec.get("id")]
                    })

    # 3. 彙整狀態與旗標
    for rec in records:
        audit = rec["audit"]
        seen_keys = set()
        unique_issues = []
        for issue in audit["issues"]:
            key = (issue["type"], tuple(sorted(issue.get("related_ids", []))))
            if key not in seen_keys:
                seen_keys.add(key)
                unique_issues.append(issue)
        audit["issues"] = unique_issues

        has_error = any(iss["severity"] == "error" for iss in audit["issues"])
        has_warning = any(iss["severity"] == "warning" for iss in audit["issues"])

        if has_error:
            audit["status"] = "error"
            audit["has_issues"] = True
        elif has_warning:
            audit["status"] = "warning"
            audit["has_issues"] = True
        else:
            audit["status"] = "normal"
            audit["has_issues"] = False

    return records


def get_audit_summary(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    統計稽核概要數據
    """
    total = len(records)
    normal_count = 0
    duplicate_count = 0
    downgrade_count = 0
    amount_error_count = 0
    id_error_count = 0
    date_error_count = 0
    total_issues_count = 0

    for rec in records:
        audit = rec.get("audit", {})
        if audit.get("status") == "normal":
            normal_count += 1
        else:
            total_issues_count += 1

        if audit.get("is_duplicate"):
            duplicate_count += 1
        if audit.get("is_downgrade"):
            downgrade_count += 1
        if audit.get("is_amount_error"):
            amount_error_count += 1
        if audit.get("is_id_error"):
            id_error_count += 1
        if audit.get("is_date_error"):
            date_error_count += 1

    return {
        "total_records": total,
        "normal_records": normal_count,
        "total_issues": total_issues_count,
        "duplicate_records": duplicate_count,
        "downgrade_records": downgrade_count,
        "amount_error_records": amount_error_count,
        "id_error_records": id_error_count,
        "date_error_records": date_error_count
    }
