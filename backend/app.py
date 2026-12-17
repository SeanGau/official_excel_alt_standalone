"""
app.py
客語認證獎勵金審核與管理系統 - 後端服務
提供 RESTful API 及靜態網頁託管
"""

import os
import sys
import csv
import io
import shutil
import webbrowser
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import urllib.parse

from fastapi import FastAPI, HTTPException, Body
from fastapi.responses import HTMLResponse, StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import openpyxl

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from audit_engine import run_audit, get_audit_summary, get_expected_reward

CSV_FILE = str(ROOT_DIR / "data" / "fake_data.csv")
BACKUP_FILE = str(ROOT_DIR / "data" / "fake_data_backup.csv")
STATIC_DIR = str(BASE_DIR / "static")
CSV_HEADERS = [
    '申請機關單位', '職稱', '人員區分', '姓名', '身分證字號',
    '身腔調別', '編號', '級別', '編號', '獎勵金額',
    '預算年度', '認證年度', '登載日期', '測驗日期', '備註'
]

app = FastAPI(title="客語能力認證獎勵金審核與管理系統")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 記憶體內快取資料庫
RECORDS: List[Dict[str, Any]] = []
HAS_UNSAVED_CHANGES = False


def load_records_from_csv(filepath=CSV_FILE) -> List[Dict[str, Any]]:
    if not os.path.exists(filepath):
        return []
    records = []
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        try:
            headers = next(reader)
        except StopIteration:
            return []
        
        for idx, row in enumerate(reader, start=1):
            if not row:
                continue
            # 安全補足長度至 15 欄
            while len(row) < 15:
                row.append("")
            
            rec = {
                "id": idx,
                "申請機關單位": row[0].strip(),
                "職稱": row[1].strip(),
                "人員區分": row[2].strip(),
                "姓名": row[3].strip(),
                "身分證字號": row[4].strip(),
                "身腔調別": row[5].strip(),
                "腔調編號": row[6].strip(),
                "級別": row[7].strip(),
                "級別編號": row[8].strip(),
                "獎勵金額": int(float(row[9])) if row[9].strip().replace('.', '', 1).isdigit() else 0,
                "預算年度": row[10].strip(),
                "認證年度": row[11].strip(),
                "登載日期": row[12].strip(),
                "測驗日期": row[13].strip(),
                "備註": row[14].strip()
            }
            records.append(rec)
    return records


# 模組載入時立即讀取並稽核一次
RECORDS = load_records_from_csv()
run_audit(RECORDS)


def save_records_to_csv(filepath=CSV_FILE) -> bool:
    global RECORDS
    if os.path.exists(filepath):
        # 備份原檔案
        try:
            shutil.copyfile(filepath, BACKUP_FILE)
        except Exception as e:
            print(f"備份舊檔失敗: {e}")

    with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(CSV_HEADERS)
        for rec in RECORDS:
            writer.writerow([
                rec.get("申請機關單位", ""),
                rec.get("職稱", ""),
                rec.get("人員區分", ""),
                rec.get("姓名", ""),
                rec.get("身分證字號", ""),
                rec.get("身腔調別", ""),
                rec.get("腔調編號", ""),
                rec.get("級別", ""),
                rec.get("級別編號", ""),
                rec.get("獎勵金額", 0),
                rec.get("預算年度", ""),
                rec.get("認證年度", ""),
                rec.get("登載日期", ""),
                rec.get("測驗日期", ""),
                rec.get("備註", "")
            ])
    return True


# 啟動時載入資料並執行稽核
@app.on_event("startup")
def startup_event():
    global RECORDS, HAS_UNSAVED_CHANGES
    if not RECORDS:
        RECORDS = load_records_from_csv()
        run_audit(RECORDS)
    HAS_UNSAVED_CHANGES = False
    print(f"服務就緒：包含 {len(RECORDS)} 筆資料，稽核完成。")


@app.get("/api/records")
def get_records():
    """取得所有案件紀錄與整體稽核摘要"""
    global RECORDS, HAS_UNSAVED_CHANGES
    run_audit(RECORDS)
    summary = get_audit_summary(RECORDS)
    return {
        "success": True,
        "has_unsaved_changes": HAS_UNSAVED_CHANGES,
        "summary": summary,
        "data": RECORDS
    }


@app.post("/api/records")
def create_record(record_data: Dict[str, Any] = Body(...)):
    """新增一筆案件紀錄"""
    global RECORDS, HAS_UNSAVED_CHANGES
    new_id = max([r.get("id", 0) for r in RECORDS], default=0) + 1
    
    # 預設獎勵金額帶入
    category = record_data.get("人員區分", "民眾")
    level = record_data.get("級別", "初級")
    reward = record_data.get("獎勵金額")
    if reward is None or reward == 0:
        reward = get_expected_reward(category, level)
    else:
        try:
            reward = int(float(reward))
        except (ValueError, TypeError):
            reward = 0

    new_rec = {
        "id": new_id,
        "申請機關單位": str(record_data.get("申請機關單位", "")).strip(),
        "職稱": str(record_data.get("職稱", "")).strip(),
        "人員區分": str(category).strip(),
        "姓名": str(record_data.get("姓名", "")).strip(),
        "身分證字號": str(record_data.get("身分證字號", "")).strip().upper(),
        "身腔調別": str(record_data.get("身腔調別", "")).strip(),
        "腔調編號": str(record_data.get("腔調編號", "")).strip(),
        "級別": str(level).strip(),
        "級別編號": str(record_data.get("級別編號", "")).strip(),
        "獎勵金額": reward,
        "預算年度": str(record_data.get("預算年度", "")).strip(),
        "認證年度": str(record_data.get("認證年度", "")).strip(),
        "登載日期": str(record_data.get("登載日期", "")).strip(),
        "測驗日期": str(record_data.get("測驗日期", "")).strip(),
        "備註": str(record_data.get("備註", "")).strip()
    }
    
    RECORDS.append(new_rec)
    HAS_UNSAVED_CHANGES = True
    run_audit(RECORDS)
    
    return {
        "success": True,
        "message": f"成功新增案件 #{new_id}",
        "record": new_rec,
        "summary": get_audit_summary(RECORDS)
    }


@app.put("/api/records/{record_id}")
def update_record(record_id: int, record_data: Dict[str, Any] = Body(...)):
    """編輯現有案件紀錄"""
    global RECORDS, HAS_UNSAVED_CHANGES
    target_rec = None
    for r in RECORDS:
        if r.get("id") == record_id:
            target_rec = r
            break
    
    if not target_rec:
        raise HTTPException(status_code=404, detail="找不到該筆案件紀錄")
    
    for key in [
        "申請機關單位", "職稱", "人員區分", "姓名", "身腔調別",
        "腔調編號", "級別", "級別編號", "預算年度", "認證年度",
        "登載日期", "測驗日期", "備註"
    ]:
        if key in record_data:
            target_rec[key] = str(record_data[key]).strip()

    if "身分證字號" in record_data:
        target_rec["身分證字號"] = str(record_data["身分證字號"]).strip().upper()

    if "獎勵金額" in record_data:
        try:
            target_rec["獎勵金額"] = int(float(record_data["獎勵金額"]))
        except (ValueError, TypeError):
            pass

    HAS_UNSAVED_CHANGES = True
    run_audit(RECORDS)
    
    return {
        "success": True,
        "message": f"案件 #{record_id} 更新成功",
        "record": target_rec,
        "summary": get_audit_summary(RECORDS)
    }


@app.delete("/api/records/{record_id}")
def delete_record(record_id: int):
    """刪除一筆案件紀錄"""
    global RECORDS, HAS_UNSAVED_CHANGES
    idx_to_remove = None
    for idx, r in enumerate(RECORDS):
        if r.get("id") == record_id:
            idx_to_remove = idx
            break
            
    if idx_to_remove is None:
        raise HTTPException(status_code=404, detail="找不到該筆案件紀錄")
        
    removed = RECORDS.pop(idx_to_remove)
    HAS_UNSAVED_CHANGES = True
    run_audit(RECORDS)
    
    return {
        "success": True,
        "message": f"成功刪除案件 #{record_id} ({removed.get('姓名')})",
        "summary": get_audit_summary(RECORDS)
    }


@app.post("/api/save")
def save_data():
    """將目前的變更儲存回 fake_data.csv"""
    global HAS_UNSAVED_CHANGES
    success = save_records_to_csv()
    if success:
        HAS_UNSAVED_CHANGES = False
        return {"success": True, "message": f"已成功儲存 {len(RECORDS)} 筆資料至 {CSV_FILE} (原檔案已備份為 {BACKUP_FILE})"}
    else:
        raise HTTPException(status_code=500, detail="儲存失敗")


@app.post("/api/reload")
def reload_data():
    """從 fake_data.csv 重新載入，捨棄未儲存的變更"""
    global RECORDS, HAS_UNSAVED_CHANGES
    RECORDS = load_records_from_csv()
    run_audit(RECORDS)
    HAS_UNSAVED_CHANGES = False
    return {"success": True, "message": f"已重新載入 {len(RECORDS)} 筆資料", "summary": get_audit_summary(RECORDS)}


@app.get("/api/export/csv")
def export_csv():
    """匯出當前最新資料為 CSV 檔"""
    global RECORDS
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(CSV_HEADERS)
    for rec in RECORDS:
        writer.writerow([
            rec.get("申請機關單位", ""),
            rec.get("職稱", ""),
            rec.get("人員區分", ""),
            rec.get("姓名", ""),
            rec.get("身分證字號", ""),
            rec.get("身腔調別", ""),
            rec.get("腔調編號", ""),
            rec.get("級別", ""),
            rec.get("級別編號", ""),
            rec.get("獎勵金額", 0),
            rec.get("預算年度", ""),
            rec.get("認證年度", ""),
            rec.get("登載日期", ""),
            rec.get("測驗日期", ""),
            rec.get("備註", "")
        ])
    
    csv_bytes = output.getvalue().encode('utf-8-sig')
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"hakka_grant_{timestamp}.csv"
    encoded_filename = urllib.parse.quote(f"客語認證獎勵金清冊_{timestamp}.csv")
    return StreamingResponse(
        io.BytesIO(csv_bytes),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename=\"{filename}\"; filename*=UTF-8''{encoded_filename}"}
    )


@app.get("/api/export/xlsx")
def export_xlsx():
    """匯出當前最新資料為 Excel (.xlsx) 檔"""
    global RECORDS
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "客語獎勵金清冊"

    # 標題列
    headers_with_audit = CSV_HEADERS + ["稽核結果說明"]
    ws.append(headers_with_audit)

    # 樣式自訂
    header_fill = openpyxl.styles.PatternFill(start_color="1F2937", end_color="1F2937", fill_type="solid")
    header_font = openpyxl.styles.Font(name="微軟正黑體", size=11, bold=True, color="FFFFFF")
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = openpyxl.styles.Alignment(horizontal="center", vertical="center")

    for rec in RECORDS:
        audit = rec.get("audit", {})
        issues_text = "; ".join([f"[{i['title']}] {i['message']}" for i in audit.get("issues", [])])
        if not issues_text:
            issues_text = "合格無異常"
            
        row = [
            rec.get("申請機關單位", ""),
            rec.get("職稱", ""),
            rec.get("人員區分", ""),
            rec.get("姓名", ""),
            rec.get("身分證字號", ""),
            rec.get("身腔調別", ""),
            rec.get("腔調編號", ""),
            rec.get("級別", ""),
            rec.get("級別編號", ""),
            rec.get("獎勵金額", 0),
            rec.get("預算年度", ""),
            rec.get("認證年度", ""),
            rec.get("登載日期", ""),
            rec.get("測驗日期", ""),
            rec.get("備註", ""),
            issues_text
        ]
        ws.append(row)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"hakka_grant_{timestamp}.xlsx"
    encoded_filename = urllib.parse.quote(f"客語認證獎勵金清冊_{timestamp}.xlsx")
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=\"{filename}\"; filename*=UTF-8''{encoded_filename}"}
    )


# 靜態檔案託管
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/")
def serve_index():
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return HTMLResponse("<h1>請先建立 static/index.html</h1>")


if __name__ == "__main__":
    import uvicorn
    
    port = 8000
    print(f"==================================================")
    print(f" 客語能力認證獎勵金審核與管理系統")
    print(f" 服務位址: http://127.0.0.1:{port}")
    print(f" 請於瀏覽器開啟上述位址使用。按 Ctrl+C 結束服務。")
    print(f"==================================================")
    
    # 若無指定 --no-browser 則自動開啟瀏覽器
    if "--no-browser" not in sys.argv:
        try:
            webbrowser.open(f"http://127.0.0.1:{port}")
        except Exception:
            pass
            
    uvicorn.run(app, host="127.0.0.1", port=port, reload=False)
