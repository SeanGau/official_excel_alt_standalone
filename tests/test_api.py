"""
test_api.py
測試 FastAPI 後端 API 端點完整性與資料互動
"""
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR / "backend") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "backend"))

from fastapi.testclient import TestClient
from app import app, load_records_from_csv

def test_api():
    client = TestClient(app)

    # 1. 取得所有案件與摘要
    res = client.get("/api/records")
    assert res.status_code == 200, f"GET /api/records 失敗: {res.text}"
    data = res.json()
    assert data["success"] is True
    assert "summary" in data
    assert "data" in data
    assert len(data["data"]) >= 100
    print("✅ GET /api/records 測試通過，案件筆數:", len(data["data"]))
    print("   摘要:", data["summary"])

    # 2. 新增案件
    new_payload = {
        "申請機關單位": "新竹縣竹北市公所",
        "職稱": "民眾",
        "人員區分": "民眾",
        "姓名": "測試員",
        "身分證字號": "A123456789",
        "身腔調別": "四縣",
        "腔調編號": "01",
        "級別": "初級",
        "級別編號": "02",
        "獎勵金額": 1800,
        "預算年度": "113",
        "認證年度": "113",
        "登載日期": "2024/11/18",
        "測驗日期": "2024/09/07",
        "備註": "單元測試案件"
    }
    res_post = client.post("/api/records", json=new_payload)
    assert res_post.status_code == 200, f"POST /api/records 失敗: {res_post.text}"
    created = res_post.json()
    new_id = created["record"]["id"]
    print(f"✅ POST /api/records 測試通過，成功建立案件 #{new_id}")

    # 3. 編輯案件
    update_payload = {
        "獎勵金額": 2500,
        "備註": "更新測試金額"
    }
    res_put = client.put(f"/api/records/{new_id}", json=update_payload)
    assert res_put.status_code == 200, f"PUT /api/records/{new_id} 失敗: {res_put.text}"
    updated = res_put.json()
    assert updated["record"]["獎勵金額"] == 2500
    # 此時應檢驗出金額不符警告
    assert updated["record"]["audit"]["is_amount_error"] is True
    print(f"✅ PUT /api/records/{new_id} 測試通過，金額不符即時稽核成功！")

    # 4. 刪除該測試案件
    res_del = client.delete(f"/api/records/{new_id}")
    assert res_del.status_code == 200, f"DELETE /api/records/{new_id} 失敗: {res_del.text}"
    print(f"✅ DELETE /api/records/{new_id} 測試通過")

    # 5. 測試靜態網頁 /
    res_index = client.get("/")
    assert res_index.status_code == 200
    assert "客語能力認證獎勵金" in res_index.text
    print("✅ GET / 測試通過，靜態首頁正常渲染")

    # 6. 測試匯出 Excel 與 CSV 端點
    res_csv = client.get("/api/export/csv")
    assert res_csv.status_code == 200
    assert len(res_csv.content) > 1000
    print("✅ GET /api/export/csv 測試通過")

    res_xlsx = client.get("/api/export/xlsx")
    assert res_xlsx.status_code == 200
    assert len(res_xlsx.content) > 1000
    print("✅ GET /api/export/xlsx 測試通過")

    print("\n🎉 所有後端 API 單元測試均 100% 通過！")

if __name__ == "__main__":
    test_api()
