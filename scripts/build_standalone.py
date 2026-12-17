"""
build_standalone.py
將 data/fake_data.csv 與完整的純前端審核介面打包為單一獨立的 demo/index.html
無需後端、無需 Python 伺服器，雙擊即可在任何瀏覽器中運行。
"""

import csv
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CSV = ROOT_DIR / "data" / "fake_data.csv"
DEFAULT_OUTPUT = ROOT_DIR / "demo" / "index.html"

def load_data(filepath=DEFAULT_CSV):
    records = []
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        headers = next(reader)
        for idx, row in enumerate(reader, 1):
            if not row:
                continue
            while len(row) < 15:
                row.append('')
            records.append({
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
            })
    return records

def build(csv_path=DEFAULT_CSV, output_path=DEFAULT_OUTPUT):
    records = load_data(csv_path)
    json_data = json.dumps(records, ensure_ascii=False)

    html_content = f'''<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>客語能力認證獎勵金 審核管理系統 (純前端單機版)</title>
  <!-- Tailwind CSS -->
  <script src="https://cdn.tailwindcss.com"></script>
  <!-- Vue 3 -->
  <script src="https://cdn.jsdelivr.net/npm/vue@3/dist/vue.global.prod.js"></script>
  <!-- Font Awesome -->
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
  <style>
    [v-cloak] {{ display: none; }}
    ::-webkit-scrollbar {{ width: 8px; height: 8px; }}
    ::-webkit-scrollbar-track {{ background: #f1f5f9; }}
    ::-webkit-scrollbar-thumb {{ background: #cbd5e1; border-radius: 4px; }}
    ::-webkit-scrollbar-thumb:hover {{ background: #94a3b8; }}
  </style>
</head>
<body class="bg-slate-50 text-slate-800 antialiased min-h-screen">
  <div id="app" v-cloak class="flex flex-col min-h-screen">

    <!-- 頂部導覽列 Header -->
    <header class="bg-slate-900 text-white shadow-lg sticky top-0 z-30 border-b border-slate-800">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <div class="flex items-center space-x-3">
          <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-teal-500 to-emerald-400 flex items-center justify-center text-white shadow-md shadow-teal-500/30">
            <i class="fa-solid fa-award text-xl"></i>
          </div>
          <div>
            <div class="flex items-center space-x-2">
              <h1 class="text-lg font-bold tracking-tight text-white">客語能力認證獎勵金 審核管理系統</h1>
              <span class="text-xs px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 font-medium">純 HTML+JS+CSS 單機版</span>
            </div>
            <p class="text-xs text-slate-400">雙擊直接使用 ‧ 免裝伺服器 ‧ 內建重複申請與高級後申請低級智慧稽核</p>
          </div>
        </div>

        <!-- 右側動作列 -->
        <div class="flex items-center space-x-2.5">
          <!-- 隱藏的檔案上傳 input -->
          <input type="file" ref="fileInput" @change="handleFileUpload" accept=".csv" class="hidden">

          <!-- 載入 CSV -->
          <button @click="$refs.fileInput.click()" class="px-3 py-1.5 text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-lg border border-slate-700 flex items-center space-x-1.5 transition">
            <i class="fa-solid fa-folder-open text-teal-400"></i>
            <span>載入 CSV 檔案</span>
          </button>

          <!-- 匯出 CSV -->
          <button @click="exportCsv" class="px-3.5 py-1.5 text-xs font-semibold bg-teal-600 hover:bg-teal-500 text-white rounded-lg shadow-sm flex items-center space-x-1.5 transition">
            <i class="fa-solid fa-download"></i>
            <span>匯出稽核清冊 (CSV)</span>
          </button>

          <!-- 重置回預設資料 -->
          <button @click="resetToDefault" class="p-2 text-slate-400 hover:text-white hover:bg-slate-800 rounded-lg transition" title="重置為預設測試假資料">
            <i class="fa-solid fa-arrows-rotate"></i>
          </button>
        </div>
      </div>
    </header>

    <!-- 主要內容區 -->
    <main class="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">

      <!-- 稽核 KPI 指標看板 (Audit Dashboard Cards) -->
      <section class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3 sm:gap-4">
        
        <!-- 總案件數 -->
        <div @click="setFilterType('all')"
          class="bg-white p-4 rounded-2xl border shadow-sm cursor-pointer transition-all hover:shadow-md relative overflow-hidden group"
          :class="activeFilterType === 'all' ? 'border-teal-500 ring-2 ring-teal-500/20' : 'border-slate-200/80 hover:border-slate-300'">
          <div class="flex items-center justify-between">
            <span class="text-xs font-medium text-slate-500">總申報案件</span>
            <div class="w-8 h-8 rounded-xl bg-slate-100 flex items-center justify-center text-slate-600 group-hover:bg-slate-200 transition">
              <i class="fa-solid fa-folder-open text-xs"></i>
            </div>
          </div>
          <div class="mt-2 flex items-baseline space-x-2">
            <span class="text-2xl font-bold text-slate-800 tracking-tight">{{{{ summary.total_records }}}}</span>
            <span class="text-xs text-slate-400">筆資料</span>
          </div>
          <div class="mt-1 text-[11px] text-slate-500">所有申請資料</div>
        </div>

        <!-- 審核合格 -->
        <div @click="setFilterType('normal')"
          class="bg-white p-4 rounded-2xl border shadow-sm cursor-pointer transition-all hover:shadow-md relative overflow-hidden group"
          :class="activeFilterType === 'normal' ? 'border-emerald-500 ring-2 ring-emerald-500/20' : 'border-slate-200/80 hover:border-slate-300'">
          <div class="flex items-center justify-between">
            <span class="text-xs font-medium text-emerald-700">審核合格</span>
            <div class="w-8 h-8 rounded-xl bg-emerald-50 flex items-center justify-center text-emerald-600 group-hover:bg-emerald-100 transition">
              <i class="fa-solid fa-circle-check text-xs"></i>
            </div>
          </div>
          <div class="mt-2 flex items-baseline space-x-2">
            <span class="text-2xl font-bold text-emerald-600 tracking-tight">{{{{ summary.normal_records }}}}</span>
            <span class="text-xs text-emerald-600/70 font-medium">件</span>
          </div>
          <div class="mt-1 text-[11px] text-emerald-600/80">資格無異常</div>
        </div>

        <!-- 🚨 疑似重複申請 (重點稽核) -->
        <div @click="setFilterType('duplicate')"
          class="bg-gradient-to-br from-rose-50 to-red-50/50 p-4 rounded-2xl border shadow-sm cursor-pointer transition-all hover:shadow-md relative overflow-hidden group"
          :class="activeFilterType === 'duplicate' ? 'border-rose-500 ring-2 ring-rose-500/20' : 'border-rose-200 hover:border-rose-400'">
          <div class="flex items-center justify-between">
            <span class="text-xs font-bold text-rose-700 flex items-center">
              <i class="fa-solid fa-triangle-exclamation mr-1 text-rose-600"></i>
              疑似重複申請
            </span>
            <div class="w-8 h-8 rounded-xl bg-rose-100 flex items-center justify-center text-rose-600 group-hover:bg-rose-200 transition">
              <i class="fa-solid fa-clone text-xs"></i>
            </div>
          </div>
          <div class="mt-2 flex items-baseline space-x-2">
            <span class="text-2xl font-bold text-rose-600 tracking-tight">{{{{ summary.duplicate_records }}}}</span>
            <span class="text-xs text-rose-600/70 font-medium">件衝突</span>
          </div>
          <div class="mt-1 text-[11px] text-rose-600/90 font-medium">跨機關/跨年度同級重複</div>
        </div>

        <!-- ⚠️ 高級後申請低級 (重點稽核) -->
        <div @click="setFilterType('downgrade')"
          class="bg-gradient-to-br from-amber-50 to-orange-50/50 p-4 rounded-2xl border shadow-sm cursor-pointer transition-all hover:shadow-md relative overflow-hidden group"
          :class="activeFilterType === 'downgrade' ? 'border-amber-500 ring-2 ring-amber-500/20' : 'border-amber-200 hover:border-amber-400'">
          <div class="flex items-center justify-between">
            <span class="text-xs font-bold text-amber-700 flex items-center">
              <i class="fa-solid fa-arrow-down-wide-short mr-1 text-amber-600"></i>
              高級後申請低級
            </span>
            <div class="w-8 h-8 rounded-xl bg-amber-100 flex items-center justify-center text-amber-600 group-hover:bg-amber-200 transition">
              <i class="fa-solid fa-stairs text-xs"></i>
            </div>
          </div>
          <div class="mt-2 flex items-baseline space-x-2">
            <span class="text-2xl font-bold text-amber-600 tracking-tight">{{{{ summary.downgrade_records }}}}</span>
            <span class="text-xs text-amber-600/70 font-medium">件降級</span>
          </div>
          <div class="mt-1 text-[11px] text-amber-700/90 font-medium">取得高級後回頭請領</div>
        </div>

        <!-- 💡 其他異常 -->
        <div @click="setFilterType('other_issues')"
          class="col-span-2 sm:col-span-1 bg-white p-4 rounded-2xl border shadow-sm cursor-pointer transition-all hover:shadow-md relative overflow-hidden group"
          :class="activeFilterType === 'other_issues' ? 'border-purple-500 ring-2 ring-purple-500/20' : 'border-slate-200/80 hover:border-slate-300'">
          <div class="flex items-center justify-between">
            <span class="text-xs font-medium text-purple-700">其他異常案件</span>
            <div class="w-8 h-8 rounded-xl bg-purple-50 flex items-center justify-center text-purple-600 group-hover:bg-purple-100 transition">
              <i class="fa-solid fa-bolt text-xs"></i>
            </div>
          </div>
          <div class="mt-2 flex items-baseline space-x-2">
            <span class="text-2xl font-bold text-purple-600 tracking-tight">{{{{ summary.amount_error_records + summary.id_error_records + summary.date_error_records }}}}</span>
            <span class="text-xs text-purple-600/70 font-medium">件</span>
          </div>
          <div class="mt-1 text-[11px] text-purple-600/80">金額/證號/時序異常</div>
        </div>

      </section>

      <!-- 查詢、搜尋與多維度篩選工具列 Toolbar -->
      <section class="bg-white rounded-2xl p-4 sm:p-5 border border-slate-200/80 shadow-sm space-y-4">
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-3">
          
          <!-- 全域關鍵字搜尋 Search Input -->
          <div class="relative flex-1 max-w-lg">
            <div class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-slate-400">
              <i class="fa-solid fa-magnifying-glass text-sm"></i>
            </div>
            <input type="text" v-model="searchKeyword" placeholder="搜尋姓名、身分證字號、機關名稱、備註..."
              class="w-full pl-10 pr-9 py-2 text-sm bg-slate-50 hover:bg-slate-100/80 focus:bg-white border border-slate-200 focus:border-teal-500 rounded-xl focus:outline-none focus:ring-2 focus:ring-teal-500/20 transition placeholder-slate-400 text-slate-800">
            <button v-if="searchKeyword" @click="searchKeyword = ''" class="absolute inset-y-0 right-0 pr-3 flex items-center text-slate-400 hover:text-slate-600">
              <i class="fa-solid fa-xmark text-xs"></i>
            </button>
          </div>

          <!-- 右側新增按鈕 -->
          <div class="flex items-center space-x-2">
            <button @click="openCreateModal" class="px-4 py-2 text-sm font-semibold bg-teal-600 hover:bg-teal-700 text-white rounded-xl shadow-md shadow-teal-600/20 flex items-center space-x-2 transition">
              <i class="fa-solid fa-plus text-xs"></i>
              <span>新增申請案件</span>
            </button>
          </div>
        </div>

        <!-- 快速篩選標籤 Chips -->
        <div class="flex flex-wrap items-center gap-2 pt-1 border-t border-slate-100">
          <span class="text-xs font-semibold text-slate-500 mr-1 flex items-center">
            <i class="fa-solid fa-filter text-[10px] mr-1 text-slate-400"></i>稽核狀態：
          </span>
          <button @click="setFilterType('all')"
            class="px-2.5 py-1 text-xs rounded-lg font-medium transition"
            :class="activeFilterType === 'all' ? 'bg-slate-800 text-white shadow-sm' : 'bg-slate-100 hover:bg-slate-200 text-slate-600'">
            全部 ({{{{ summary.total_records }}}})
          </button>
          <button @click="setFilterType('duplicate')"
            class="px-2.5 py-1 text-xs rounded-lg font-medium transition flex items-center space-x-1"
            :class="activeFilterType === 'duplicate' ? 'bg-rose-600 text-white shadow-sm shadow-rose-600/20' : 'bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-200/60'">
            <span>🚨 疑似重複申請 ({{{{ summary.duplicate_records }}}})</span>
          </button>
          <button @click="setFilterType('downgrade')"
            class="px-2.5 py-1 text-xs rounded-lg font-medium transition flex items-center space-x-1"
            :class="activeFilterType === 'downgrade' ? 'bg-amber-600 text-white shadow-sm shadow-amber-600/20' : 'bg-amber-50 hover:bg-amber-100 text-amber-700 border border-amber-200/60'">
            <span>⚠️ 高級後申請低級 ({{{{ summary.downgrade_records }}}})</span>
          </button>
          <button @click="setFilterType('issues')"
            class="px-2.5 py-1 text-xs rounded-lg font-medium transition"
            :class="activeFilterType === 'issues' ? 'bg-purple-600 text-white shadow-sm' : 'bg-purple-50 hover:bg-purple-100 text-purple-700 border border-purple-200/60'">
            💥 任何異常案件 ({{{{ summary.total_issues }}}})
          </button>
          <button @click="setFilterType('normal')"
            class="px-2.5 py-1 text-xs rounded-lg font-medium transition"
            :class="activeFilterType === 'normal' ? 'bg-emerald-600 text-white shadow-sm' : 'bg-emerald-50 hover:bg-emerald-100 text-emerald-700 border border-emerald-200/60'">
            ✅ 審核合格 ({{{{ summary.normal_records }}}})
          </button>
        </div>

        <!-- 下拉篩選器 (Dropdown Selects) -->
        <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2.5 pt-2">
          
          <!-- 申請機關單位 -->
          <div>
            <label class="block text-[11px] font-medium text-slate-500 mb-1">申請機關單位</label>
            <select v-model="filterAgency" class="w-full text-xs bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-1.5 focus:border-teal-500 focus:outline-none focus:ring-1 focus:ring-teal-500 text-slate-700">
              <option value="">全部機關 ({{{{ uniqueAgencies.length }}}})</option>
              <option v-for="ag in uniqueAgencies" :key="ag" :value="ag">{{{{ ag }}}}</option>
            </select>
          </div>

          <!-- 人員區分 -->
          <div>
            <label class="block text-[11px] font-medium text-slate-500 mb-1">人員區分</label>
            <select v-model="filterCategory" class="w-full text-xs bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-1.5 focus:border-teal-500 focus:outline-none focus:ring-1 focus:ring-teal-500 text-slate-700">
              <option value="">全部人員區分</option>
              <option value="公教人員">公教人員</option>
              <option value="民眾">民眾</option>
              <option value="學生">學生</option>
            </select>
          </div>

          <!-- 身腔調別 -->
          <div>
            <label class="block text-[11px] font-medium text-slate-500 mb-1">身腔調別</label>
            <select v-model="filterDialect" class="w-full text-xs bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-1.5 focus:border-teal-500 focus:outline-none focus:ring-1 focus:ring-teal-500 text-slate-700">
              <option value="">全部腔調</option>
              <option value="四縣">四縣</option>
              <option value="海陸">海陸</option>
              <option value="大埔">大埔</option>
              <option value="饒平">饒平</option>
              <option value="詔安">詔安</option>
            </select>
          </div>

          <!-- 級別 -->
          <div>
            <label class="block text-[11px] font-medium text-slate-500 mb-1">認證級別</label>
            <select v-model="filterLevel" class="w-full text-xs bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-1.5 focus:border-teal-500 focus:outline-none focus:ring-1 focus:ring-teal-500 text-slate-700">
              <option value="">全部級別</option>
              <option value="基礎級">基礎級</option>
              <option value="初級">初級</option>
              <option value="中級">中級</option>
              <option value="中高級">中高級</option>
              <option value="高級">高級</option>
            </select>
          </div>

          <!-- 認證年度 -->
          <div>
            <label class="block text-[11px] font-medium text-slate-500 mb-1">認證年度</label>
            <div class="flex items-center space-x-1.5">
              <select v-model="filterYear" class="w-full text-xs bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-1.5 focus:border-teal-500 focus:outline-none focus:ring-1 focus:ring-teal-500 text-slate-700">
                <option value="">全部年度</option>
                <option v-for="yr in uniqueYears" :key="yr" :value="yr">{{{{ yr }}}} 年度</option>
              </select>
              <button v-if="hasFilters" @click="clearAllFilters" class="px-2 py-1.5 text-xs text-rose-600 hover:bg-rose-50 rounded-lg transition whitespace-nowrap" title="重設所有篩選">
                <i class="fa-solid fa-rotate-left"></i>
              </button>
            </div>
          </div>

        </div>

      </section>

      <!-- 資料表格區域 Table Section -->
      <section class="bg-white rounded-2xl border border-slate-200/80 shadow-sm overflow-hidden flex flex-col">
        
        <!-- 表格頂部資訊列 -->
        <div class="px-5 py-3.5 border-b border-slate-200/80 flex items-center justify-between text-xs text-slate-600 bg-slate-50/50">
          <div class="flex items-center space-x-2">
            <span>檢視案件清單：</span>
            <span class="font-bold text-slate-800">{{{{ filteredRecords.length }}}}</span>
            <span>筆資料符合條件</span>
            <span v-if="filteredRecords.length !== records.length" class="text-slate-400">（總數 {{{{ records.length }}}} 筆）</span>
          </div>

          <!-- 每頁筆數 -->
          <div class="flex items-center space-x-2">
            <span>每頁顯示：</span>
            <select v-model.number="pageSize" class="text-xs bg-white border border-slate-200 rounded px-2 py-1 focus:border-teal-500 focus:outline-none">
              <option :value="10">10 筆</option>
              <option :value="25">25 筆</option>
              <option :value="50">50 筆</option>
              <option :value="100">100 筆</option>
              <option :value="99999">全部顯示</option>
            </select>
          </div>
        </div>

        <!-- 表格容器 -->
        <div class="overflow-x-auto min-h-[380px]">
          <table class="w-full text-left border-collapse text-xs">
            <thead>
              <tr class="bg-slate-100/90 text-slate-700 font-semibold border-b border-slate-200 select-none">
                <th @click="toggleSort('id')" class="py-3 px-3 w-14 cursor-pointer hover:bg-slate-200/70 transition">
                  <div class="flex items-center space-x-1">
                    <span>#</span>
                    <i class="fa-solid text-[10px]" :class="getSortIcon('id')"></i>
                  </div>
                </th>
                <th class="py-3 px-3 w-40">稽核狀態</th>
                <th @click="toggleSort('姓名')" class="py-3 px-3 cursor-pointer hover:bg-slate-200/70 transition">
                  <div class="flex items-center space-x-1">
                    <span>申請人 / 證號</span>
                    <i class="fa-solid text-[10px]" :class="getSortIcon('姓名')"></i>
                  </div>
                </th>
                <th @click="toggleSort('申請機關單位')" class="py-3 px-3 cursor-pointer hover:bg-slate-200/70 transition">
                  <div class="flex items-center space-x-1">
                    <span>申請機關單位 / 職稱</span>
                    <i class="fa-solid text-[10px]" :class="getSortIcon('申請機關單位')"></i>
                  </div>
                </th>
                <th @click="toggleSort('身腔調別')" class="py-3 px-3 cursor-pointer hover:bg-slate-200/70 transition">
                  <div class="flex items-center space-x-1">
                    <span>腔調</span>
                    <i class="fa-solid text-[10px]" :class="getSortIcon('身腔調別')"></i>
                  </div>
                </th>
                <th @click="toggleSort('級別')" class="py-3 px-3 cursor-pointer hover:bg-slate-200/70 transition">
                  <div class="flex items-center space-x-1">
                    <span>級別</span>
                    <i class="fa-solid text-[10px]" :class="getSortIcon('級別')"></i>
                  </div>
                </th>
                <th @click="toggleSort('獎勵金額')" class="py-3 px-3 cursor-pointer hover:bg-slate-200/70 transition">
                  <div class="flex items-center space-x-1">
                    <span>獎勵金</span>
                    <i class="fa-solid text-[10px]" :class="getSortIcon('獎勵金額')"></i>
                  </div>
                </th>
                <th @click="toggleSort('認證年度')" class="py-3 px-3 cursor-pointer hover:bg-slate-200/70 transition">
                  <div class="flex items-center space-x-1">
                    <span>年度</span>
                    <i class="fa-solid text-[10px]" :class="getSortIcon('認證年度')"></i>
                  </div>
                </th>
                <th @click="toggleSort('測驗日期')" class="py-3 px-3 cursor-pointer hover:bg-slate-200/70 transition">
                  <div class="flex items-center space-x-1">
                    <span>測驗 / 登載日</span>
                    <i class="fa-solid text-[10px]" :class="getSortIcon('測驗日期')"></i>
                  </div>
                </th>
                <th class="py-3 px-3">備註</th>
                <th class="py-3 px-3 text-center w-24">操作</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-200/70">
              <tr v-if="paginatedRecords.length === 0">
                <td colspan="11" class="py-12 text-center text-slate-400">
                  <i class="fa-solid fa-inbox text-3xl mb-2 text-slate-300 block"></i>
                  <span>查無符合條件之申請案件</span>
                </td>
              </tr>
              <tr v-for="rec in paginatedRecords" :key="rec.id"
                class="hover:bg-slate-50 transition-colors"
                :class="{{
                  'bg-rose-50/40': rec.audit?.is_duplicate,
                  'bg-amber-50/40': rec.audit?.is_downgrade,
                  'bg-purple-50/20': !rec.audit?.is_duplicate && !rec.audit?.is_downgrade && rec.audit?.has_issues
                }}">
                
                <!-- 序號 ID -->
                <td class="py-3 px-3 font-mono text-slate-400 text-[11px]">
                  #{{{{ rec.id }}}}
                </td>

                <!-- 稽核狀態徽章 -->
                <td class="py-3 px-3">
                  <div class="flex flex-wrap gap-1 items-center">
                    
                    <!-- 🚨 疑似重複申請 -->
                    <button v-if="rec.audit?.is_duplicate" @click="inspectConflict(rec)"
                      class="px-2 py-0.5 rounded-md text-[11px] font-bold bg-rose-100 text-rose-800 hover:bg-rose-200 border border-rose-300 transition flex items-center shadow-xs"
                      title="點擊檢視衝突案件對照">
                      <i class="fa-solid fa-clone mr-1 text-rose-600"></i>
                      <span>重複申請</span>
                    </button>

                    <!-- ⚠️ 高級後申請低級 -->
                    <button v-if="rec.audit?.is_downgrade" @click="inspectConflict(rec)"
                      class="px-2 py-0.5 rounded-md text-[11px] font-bold bg-amber-100 text-amber-900 hover:bg-amber-200 border border-amber-300 transition flex items-center shadow-xs"
                      title="點擊檢視降級違規對照">
                      <i class="fa-solid fa-arrow-down-wide-short mr-1 text-amber-600"></i>
                      <span>高級後低級</span>
                    </button>

                    <!-- 曾取得高級之參照標籤 -->
                    <button v-if="!rec.audit?.is_downgrade && hasIssueType(rec, 'downgrade_reference')" @click="inspectConflict(rec)"
                      class="px-1.5 py-0.5 rounded text-[10px] bg-slate-100 text-slate-600 hover:bg-slate-200 border border-slate-300 transition"
                      title="此筆為其他案件之高級基準紀錄">
                      <i class="fa-solid fa-link mr-0.5 text-slate-400"></i>
                      <span>降級基準案件</span>
                    </button>

                    <!-- 金額異常 -->
                    <span v-if="rec.audit?.is_amount_error"
                      class="px-1.5 py-0.5 rounded text-[10px] font-medium bg-yellow-100 text-yellow-800 border border-yellow-300 flex items-center"
                      title="金額與身分級別標準不符">
                      <i class="fa-solid fa-dollar-sign mr-0.5"></i> 金額不符
                    </span>

                    <!-- 身分證號異常 -->
                    <span v-if="rec.audit?.is_id_error"
                      class="px-1.5 py-0.5 rounded text-[10px] font-medium bg-red-100 text-red-800 border border-red-300 flex items-center"
                      title="身分證字號檢核碼錯誤">
                      <i class="fa-solid fa-id-card mr-0.5"></i> 證號錯誤
                    </span>

                    <!-- 時序異常 -->
                    <span v-if="rec.audit?.is_date_error"
                      class="px-1.5 py-0.5 rounded text-[10px] font-medium bg-indigo-100 text-indigo-800 border border-indigo-300 flex items-center"
                      title="登載日期早於測驗日期">
                      <i class="fa-solid fa-clock-rotate-left mr-0.5"></i> 時序異常
                    </span>

                    <!-- 正常 -->
                    <span v-if="!rec.audit?.has_issues"
                      class="px-2 py-0.5 rounded-md text-[11px] font-medium bg-emerald-50 text-emerald-700 border border-emerald-200/80 flex items-center">
                      <i class="fa-solid fa-check text-[10px] mr-1 text-emerald-500"></i> 合格
                    </span>
                  </div>
                </td>

                <!-- 申請人 / 身分證 -->
                <td class="py-3 px-3">
                  <div class="font-bold text-slate-900 flex items-center space-x-1.5">
                    <span>{{{{ rec['姓名'] }}}}</span>
                    <span class="text-[10px] px-1.5 py-0.2 rounded font-normal"
                      :class="{{
                        'bg-blue-50 text-blue-700 border border-blue-200': rec['人員區分'] === '公教人員',
                        'bg-amber-50 text-amber-700 border border-amber-200': rec['人員區分'] === '學生',
                        'bg-slate-100 text-slate-700 border border-slate-200': rec['人員區分'] === '民眾'
                      }}">
                      {{{{ rec['人員區分'] }}}}
                    </span>
                  </div>
                  <div class="font-mono text-[11px] text-slate-500 flex items-center mt-0.5">
                    <span>{{{{ rec['身分證字號'] }}}}</span>
                    <i v-if="rec.audit?.is_id_error" class="fa-solid fa-circle-exclamation text-rose-500 ml-1 text-[10px]" title="身分證檢核碼異常"></i>
                  </div>
                </td>

                <!-- 申請機關單位 / 職稱 -->
                <td class="py-3 px-3">
                  <div class="text-slate-800 font-medium truncate max-w-[180px]" :title="rec['申請機關單位']">
                    {{{{ rec['申請機關單位'] }}}}
                  </div>
                  <div class="text-[11px] text-slate-500">
                    {{{{ rec['職稱'] || '無' }}}}
                  </div>
                </td>

                <!-- 腔調 -->
                <td class="py-3 px-3">
                  <span class="font-medium text-slate-700">{{{{ rec['身腔調別'] }}}}</span>
                  <span v-if="rec['腔調編號']" class="text-[10px] text-slate-400 block font-mono">({{{{ rec['腔調編號'] }}}})</span>
                </td>

                <!-- 級別 -->
                <td class="py-3 px-3">
                  <span class="font-semibold"
                    :class="{{
                      'text-purple-700 font-bold': rec['級別'] === '高級',
                      'text-indigo-600': rec['級別'] === '中高級',
                      'text-blue-600': rec['級別'] === '中級',
                      'text-teal-600': rec['級別'] === '初級',
                      'text-slate-600': rec['級別'] === '基礎級'
                    }}">
                    {{{{ rec['級別'] }}}}
                  </span>
                  <span v-if="rec['級別編號']" class="text-[10px] text-slate-400 block font-mono">({{{{ rec['級別編號'] }}}})</span>
                </td>

                <!-- 獎勵金額 -->
                <td class="py-3 px-3">
                  <div class="font-semibold font-mono"
                    :class="rec.audit?.is_amount_error ? 'text-rose-600' : 'text-slate-900'">
                    NT$ {{{{ formatMoney(rec['獎勵金額']) }}}}
                  </div>
                  <div v-if="rec.audit?.is_amount_error" class="text-[10px] text-rose-500">
                    標準: NT$ {{{{ formatMoney(getStandardReward(rec['人員區分'], rec['級別'])) }}}}
                  </div>
                </td>

                <!-- 年度 -->
                <td class="py-3 px-3">
                  <span class="font-mono text-slate-700 font-medium">{{{{ rec['認證年度'] }}}}年</span>
                  <span v-if="rec['預算年度'] && rec['預算年度'] !== rec['認證年度']" class="text-[10px] text-slate-400 block">
                    (預算:{{{{ rec['預算年度'] }}}})
                  </span>
                </td>

                <!-- 測驗 / 登載日 -->
                <td class="py-3 px-3 font-mono text-[11px] text-slate-600">
                  <div>測: {{{{ rec['測驗日期'] || '-' }}}}</div>
                  <div class="text-slate-400">登: {{{{ rec['登載日期'] || '-' }}}}</div>
                </td>

                <!-- 備註 -->
                <td class="py-3 px-3 max-w-[130px] truncate text-slate-500" :title="rec['備註']">
                  {{{{ rec['備註'] || '-' }}}}
                </td>

                <!-- 操作按鈕 Actions -->
                <td class="py-3 px-3 text-center">
                  <div class="flex items-center justify-center space-x-1">
                    <button v-if="rec.audit?.has_issues" @click="inspectConflict(rec)"
                      class="p-1.5 text-amber-600 hover:bg-amber-100 rounded transition" title="查看稽核報告與衝突比對">
                      <i class="fa-solid fa-magnifying-glass-arrow-right text-xs"></i>
                    </button>
                    <button @click="openEditModal(rec)"
                      class="p-1.5 text-teal-600 hover:bg-teal-50 rounded transition" title="編輯案件">
                      <i class="fa-solid fa-pen-to-square text-xs"></i>
                    </button>
                    <button @click="confirmDelete(rec)"
                      class="p-1.5 text-rose-500 hover:bg-rose-50 rounded transition" title="刪除案件">
                      <i class="fa-solid fa-trash text-xs"></i>
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- 表格分頁控制 Pagination -->
        <div class="px-5 py-3 border-t border-slate-200/80 bg-slate-50/50 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs text-slate-600">
          <div>
            顯示第 <span class="font-semibold text-slate-800">{{{{ pageStart }}}}</span> 至 <span class="font-semibold text-slate-800">{{{{ pageEnd }}}}</span> 筆，共 <span class="font-semibold text-slate-800">{{{{ filteredRecords.length }}}}</span> 筆
          </div>
          <div class="flex items-center space-x-1.5">
            <button @click="currentPage = 1" :disabled="currentPage === 1"
              class="px-2.5 py-1 rounded bg-white border border-slate-200 disabled:opacity-40 hover:bg-slate-100 transition">
              <i class="fa-solid fa-angles-left"></i>
            </button>
            <button @click="currentPage--" :disabled="currentPage === 1"
              class="px-2.5 py-1 rounded bg-white border border-slate-200 disabled:opacity-40 hover:bg-slate-100 transition">
              <i class="fa-solid fa-angle-left"></i> 上一頁
            </button>
            <span class="px-3 py-1 font-medium bg-teal-50 text-teal-700 border border-teal-200 rounded">
              第 {{{{ currentPage }}}} / {{{{ totalPages || 1 }}}} 頁
            </span>
            <button @click="currentPage++" :disabled="currentPage >= totalPages"
              class="px-2.5 py-1 rounded bg-white border border-slate-200 disabled:opacity-40 hover:bg-slate-100 transition">
              下一頁 <i class="fa-solid fa-angle-right"></i>
            </button>
            <button @click="currentPage = totalPages" :disabled="currentPage >= totalPages"
              class="px-2.5 py-1 rounded bg-white border border-slate-200 disabled:opacity-40 hover:bg-slate-100 transition">
              <i class="fa-solid fa-angles-right"></i>
            </button>
          </div>
        </div>

      </section>

    </main>

    <!-- 底部版權宣告 Footer -->
    <footer class="bg-white border-t border-slate-200 py-4 text-center text-xs text-slate-400">
      客語能力認證獎勵金稽核審查系統 ‧ 純前端單機版 (支援離線直接開啟)
    </footer>

    <!-- ==================== MODALS ==================== -->

    <!-- 1. 衝突與稽核詳情視窗 (Conflict Inspector Modal) -->
    <div v-if="inspectingRecord" class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div class="bg-white rounded-2xl max-w-2xl w-full shadow-2xl border border-slate-200 overflow-hidden flex flex-col max-h-[90vh] animate-in fade-in zoom-in duration-150">
        
        <div class="px-6 py-4 bg-slate-900 text-white flex items-center justify-between">
          <div class="flex items-center space-x-2">
            <div class="w-7 h-7 rounded-lg bg-amber-500/20 text-amber-400 flex items-center justify-center">
              <i class="fa-solid fa-shield-halved"></i>
            </div>
            <div>
              <h3 class="font-bold text-sm">案件稽核診斷報告</h3>
              <p class="text-[11px] text-slate-400">案件編號 #{{{{ inspectingRecord.id }}}} - {{{{ inspectingRecord['姓名'] }}}} ({{{{ inspectingRecord['身分證字號'] }}}})</p>
            </div>
          </div>
          <button @click="inspectingRecord = null" class="text-slate-400 hover:text-white p-1 rounded">
            <i class="fa-solid fa-xmark text-lg"></i>
          </button>
        </div>

        <div class="p-6 overflow-y-auto space-y-4">
          <div class="bg-slate-50 p-4 rounded-xl border border-slate-200 text-xs">
            <div class="text-[11px] font-bold text-slate-500 uppercase tracking-wider mb-2">受檢案件基本資料</div>
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div><span class="text-slate-400 block">姓名</span><span class="font-bold text-slate-800">{{{{ inspectingRecord['姓名'] }}}}</span></div>
              <div><span class="text-slate-400 block">身分證字號</span><span class="font-mono text-slate-800">{{{{ inspectingRecord['身分證字號'] }}}}</span></div>
              <div><span class="text-slate-400 block">人員區分</span><span class="text-slate-800">{{{{ inspectingRecord['人員區分'] }}}}</span></div>
              <div><span class="text-slate-400 block">獎勵金</span><span class="font-bold font-mono text-slate-800">NT$ {{{{ formatMoney(inspectingRecord['獎勵金額']) }}}}</span></div>
              <div class="col-span-2"><span class="text-slate-400 block">申請機關單位</span><span class="text-slate-800">{{{{ inspectingRecord['申請機關單位'] }}}}</span></div>
              <div><span class="text-slate-400 block">腔調 / 級別</span><span class="font-bold text-teal-700">{{{{ inspectingRecord['身腔調別'] }}}} {{{{ inspectingRecord['級別'] }}}}</span></div>
              <div><span class="text-slate-400 block">認證年度 / 測驗日</span><span class="text-slate-800">{{{{ inspectingRecord['認證年度'] }}}}年 ({{{{ inspectingRecord['測驗日期'] }}}})</span></div>
            </div>
          </div>

          <div class="space-y-3">
            <div class="text-xs font-bold text-slate-700 flex items-center">
              <i class="fa-solid fa-list-check mr-1.5 text-teal-600"></i>
              稽核發現之異常事項 ({{{{ inspectingRecord.audit?.issues?.length || 0 }}}} 項)：
            </div>

            <div v-for="(iss, idx) in inspectingRecord.audit?.issues" :key="idx"
              class="p-4 rounded-xl border text-xs space-y-2"
              :class="{{
                'bg-rose-50/70 border-rose-200 text-rose-900': iss.severity === 'error' && iss.type === 'duplicate',
                'bg-amber-50/70 border-amber-200 text-amber-900': iss.severity === 'error' && iss.type === 'downgrade',
                'bg-yellow-50/70 border-yellow-200 text-yellow-900': iss.type === 'amount',
                'bg-purple-50/70 border-purple-200 text-purple-900': iss.type === 'id_card',
                'bg-indigo-50/70 border-indigo-200 text-indigo-900': iss.type === 'date_logic',
                'bg-slate-100 border-slate-200 text-slate-800': iss.type === 'downgrade_reference'
              }}">
              
              <div class="flex items-center justify-between font-bold text-sm">
                <span class="flex items-center">
                  <i class="fa-solid mr-1.5"
                    :class="{{
                      'fa-clone text-rose-600': iss.type === 'duplicate',
                      'fa-arrow-down-wide-short text-amber-600': iss.type === 'downgrade',
                      'fa-dollar-sign text-yellow-600': iss.type === 'amount',
                      'fa-id-card text-purple-600': iss.type === 'id_card',
                      'fa-clock text-indigo-600': iss.type === 'date_logic',
                      'fa-link text-slate-500': iss.type === 'downgrade_reference'
                    }}"></i>
                  {{{{ iss.title }}}}
                </span>
                <span class="text-[10px] uppercase px-2 py-0.5 rounded font-mono"
                  :class="iss.severity === 'error' ? 'bg-rose-200 text-rose-800' : 'bg-amber-200 text-amber-800'">
                  {{{{ iss.severity }}}}
                </span>
              </div>

              <p class="leading-relaxed">{{{{ iss.message }}}}</p>

              <!-- 衝突案件對照展示卡 -->
              <div v-if="iss.related_ids && iss.related_ids.length > 0" class="mt-3 pt-3 border-t border-black/10">
                <div class="text-[11px] font-bold text-slate-600 mb-2">關聯衝突之案件紀錄：</div>
                <div class="space-y-2">
                  <div v-for="relId in iss.related_ids" :key="relId"
                    class="bg-white p-3 rounded-lg border border-slate-200 shadow-2xs flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div class="space-y-0.5">
                      <div class="font-bold text-slate-800 flex items-center space-x-2">
                        <span>第 #{{{{ relId }}}} 筆案件</span>
                        <span class="text-teal-700 bg-teal-50 px-1.5 py-0.2 rounded border border-teal-200">
                          {{{{ getRecordById(relId)?.['身腔調別'] }}}} {{{{ getRecordById(relId)?.['級別'] }}}}
                        </span>
                        <span class="text-slate-500 font-normal">
                          ({{{{ getRecordById(relId)?.['認證年度'] }}}}年度)
                        </span>
                      </div>
                      <div class="text-slate-500 text-[11px]">
                        機關：{{{{ getRecordById(relId)?.['申請機關單位'] }}}} | 測驗日：{{{{ getRecordById(relId)?.['測驗日期'] }}}} | 金額：NT$ {{{{ formatMoney(getRecordById(relId)?.['獎勵金額']) }}}}
                      </div>
                    </div>
                    <button @click="openEditModal(getRecordById(relId))"
                      class="px-2.5 py-1 text-xs bg-slate-100 hover:bg-teal-50 hover:text-teal-700 text-slate-700 rounded border border-slate-200 transition shrink-0">
                      <i class="fa-solid fa-pen text-[10px] mr-1"></i>編輯該案件
                    </button>
                  </div>
                </div>
              </div>

            </div>
          </div>
        </div>

        <div class="px-6 py-3.5 bg-slate-50 border-t border-slate-200 flex items-center justify-end space-x-2">
          <button @click="openEditModal(inspectingRecord)" class="px-4 py-1.5 text-xs font-semibold bg-teal-600 hover:bg-teal-700 text-white rounded-xl transition">
            <i class="fa-solid fa-pen-to-square mr-1"></i> 編輯受檢案件
          </button>
          <button @click="inspectingRecord = null" class="px-4 py-1.5 text-xs font-medium bg-white hover:bg-slate-100 text-slate-700 border border-slate-200 rounded-xl transition">
            關閉
          </button>
        </div>

      </div>
    </div>

    <!-- 2. 編輯與新增案件視窗 (Edit / Create Record Modal) -->
    <div v-if="editingRecord" class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div class="bg-white rounded-2xl max-w-2xl w-full shadow-2xl border border-slate-200 overflow-hidden flex flex-col max-h-[95vh] animate-in fade-in zoom-in duration-150">
        
        <div class="px-6 py-4 bg-slate-900 text-white flex items-center justify-between">
          <div class="flex items-center space-x-2">
            <div class="w-7 h-7 rounded-lg bg-teal-500/20 text-teal-400 flex items-center justify-center">
              <i :class="isCreating ? 'fa-solid fa-plus' : 'fa-solid fa-pen-to-square'"></i>
            </div>
            <h3 class="font-bold text-sm">{{{{ isCreating ? '新增申請案件' : ('編輯案件 #' + editingRecord.id) }}}}</h3>
          </div>
          <button @click="editingRecord = null" class="text-slate-400 hover:text-white p-1 rounded">
            <i class="fa-solid fa-xmark text-lg"></i>
          </button>
        </div>

        <form @submit.prevent="saveEditingRecord" class="p-6 overflow-y-auto space-y-4 text-xs">
          
          <div class="space-y-3">
            <div class="font-bold text-slate-700 border-b pb-1 flex items-center">
              <i class="fa-solid fa-user text-teal-600 mr-1.5"></i> 申請人基本資訊
            </div>
            
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div>
                <label class="block font-medium text-slate-600 mb-1">姓名 <span class="text-rose-500">*</span></label>
                <input type="text" v-model="editingRecord['姓名']" required placeholder="如：鍾志偉"
                  class="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 focus:bg-white focus:border-teal-500 focus:outline-none">
              </div>

              <div>
                <label class="block font-medium text-slate-600 mb-1">身分證字號 <span class="text-rose-500">*</span></label>
                <input type="text" v-model="editingRecord['身分證字號']" @input="editingRecord['身分證字號'] = editingRecord['身分證字號'].toUpperCase()" required placeholder="首字英文加9碼數字"
                  class="w-full bg-slate-50 border rounded-lg px-3 py-1.5 font-mono uppercase focus:bg-white focus:outline-none"
                  :class="isIdValid(editingRecord['身分證字號']) ? 'border-slate-200 focus:border-teal-500' : 'border-rose-400 bg-rose-50/50 text-rose-700'">
                <p v-if="editingRecord['身分證字號'] && !isIdValid(editingRecord['身分證字號'])" class="text-[10px] text-rose-500 mt-0.5">
                  身分證檢核碼格式有誤
                </p>
              </div>

              <div>
                <label class="block font-medium text-slate-600 mb-1">人員區分 <span class="text-rose-500">*</span></label>
                <select v-model="editingRecord['人員區分']" @change="autoFillReward" class="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 focus:bg-white focus:border-teal-500 focus:outline-none">
                  <option value="民眾">民眾</option>
                  <option value="公教人員">公教人員</option>
                  <option value="學生">學生</option>
                </select>
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label class="block font-medium text-slate-600 mb-1">申請機關單位 <span class="text-rose-500">*</span></label>
                <input type="text" v-model="editingRecord['申請機關單位']" required placeholder="如：新竹縣竹東鎮公所"
                  class="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 focus:bg-white focus:border-teal-500 focus:outline-none">
              </div>

              <div>
                <label class="block font-medium text-slate-600 mb-1">職稱</label>
                <input type="text" v-model="editingRecord['職稱']" placeholder="如：課員、教師、無"
                  class="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 focus:bg-white focus:border-teal-500 focus:outline-none">
              </div>
            </div>
          </div>

          <div class="space-y-3 pt-2">
            <div class="font-bold text-slate-700 border-b pb-1 flex items-center justify-between">
              <span class="flex items-center">
                <i class="fa-solid fa-certificate text-teal-600 mr-1.5"></i> 認證級別與獎勵金填報
              </span>
              <button type="button" @click="autoFillReward" class="text-[11px] text-teal-600 hover:text-teal-800 font-medium">
                <i class="fa-solid fa-wand-magic-sparkles mr-0.5"></i> 自動帶入標準獎勵金
              </button>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-4 gap-3">
              <div>
                <label class="block font-medium text-slate-600 mb-1">身腔調別 <span class="text-rose-500">*</span></label>
                <select v-model="editingRecord['身腔調別']" @change="autoFillDialectCode" class="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 focus:bg-white focus:border-teal-500 focus:outline-none">
                  <option value="四縣">四縣</option>
                  <option value="海陸">海陸</option>
                  <option value="大埔">大埔</option>
                  <option value="饒平">饒平</option>
                  <option value="詔安">詔安</option>
                </select>
              </div>

              <div>
                <label class="block font-medium text-slate-600 mb-1">腔調編號</label>
                <input type="text" v-model="editingRecord['腔調編號']" placeholder="如：01"
                  class="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 font-mono focus:bg-white focus:border-teal-500 focus:outline-none">
              </div>

              <div>
                <label class="block font-medium text-slate-600 mb-1">級別 <span class="text-rose-500">*</span></label>
                <select v-model="editingRecord['級別']" @change="onLevelChange" class="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 focus:bg-white focus:border-teal-500 focus:outline-none">
                  <option value="基礎級">基礎級</option>
                  <option value="初級">初級</option>
                  <option value="中級">中級</option>
                  <option value="中高級">中高級</option>
                  <option value="高級">高級</option>
                </select>
              </div>

              <div>
                <label class="block font-medium text-slate-600 mb-1">級別編號</label>
                <input type="text" v-model="editingRecord['級別編號']" placeholder="如：02"
                  class="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 font-mono focus:bg-white focus:border-teal-500 focus:outline-none">
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div>
                <label class="block font-medium text-slate-600 mb-1">獎勵金額 (NT$) <span class="text-rose-500">*</span></label>
                <input type="number" v-model.number="editingRecord['獎勵金額']" required
                  class="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 font-mono font-bold text-slate-800 focus:bg-white focus:border-teal-500 focus:outline-none">
              </div>

              <div>
                <label class="block font-medium text-slate-600 mb-1">認證年度 <span class="text-rose-500">*</span></label>
                <input type="text" v-model="editingRecord['認證年度']" required placeholder="如：113"
                  class="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 font-mono focus:bg-white focus:border-teal-500 focus:outline-none">
              </div>

              <div>
                <label class="block font-medium text-slate-600 mb-1">預算年度</label>
                <input type="text" v-model="editingRecord['預算年度']" placeholder="如：113"
                  class="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 font-mono focus:bg-white focus:border-teal-500 focus:outline-none">
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label class="block font-medium text-slate-600 mb-1">測驗日期 (YYYY/MM/DD)</label>
                <input type="text" v-model="editingRecord['測驗日期']" placeholder="2024/09/07"
                  class="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 font-mono focus:bg-white focus:border-teal-500 focus:outline-none">
              </div>

              <div>
                <label class="block font-medium text-slate-600 mb-1">登載日期 (YYYY/MM/DD)</label>
                <input type="text" v-model="editingRecord['登載日期']" placeholder="2024/11/18"
                  class="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 font-mono focus:bg-white focus:border-teal-500 focus:outline-none">
              </div>
            </div>

            <div>
              <label class="block font-medium text-slate-600 mb-1">備註</label>
              <input type="text" v-model="editingRecord['備註']" placeholder="如：符合資格，核撥獎勵金"
                class="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 focus:bg-white focus:border-teal-500 focus:outline-none">
            </div>

          </div>

          <div class="pt-4 border-t border-slate-200 flex items-center justify-end space-x-2">
            <button type="button" @click="editingRecord = null"
              class="px-4 py-2 text-xs font-medium bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-xl transition">
              取消
            </button>
            <button type="submit"
              class="px-5 py-2 text-xs font-bold bg-teal-600 hover:bg-teal-700 text-white rounded-xl shadow-md shadow-teal-600/20 transition">
              <i class="fa-solid fa-check mr-1"></i> {{{{ isCreating ? '確定新增' : '儲存修改' }}}}
            </button>
          </div>

        </form>

      </div>
    </div>

    <!-- 3. 刪除確認視窗 -->
    <div v-if="deletingRecord" class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div class="bg-white rounded-2xl max-w-sm w-full p-6 shadow-2xl border border-slate-200 text-center space-y-4">
        <div class="w-12 h-12 rounded-full bg-rose-100 text-rose-600 mx-auto flex items-center justify-center text-xl">
          <i class="fa-solid fa-trash-can"></i>
        </div>
        <div>
          <h4 class="font-bold text-base text-slate-800">確定刪除此案件？</h4>
          <p class="text-xs text-slate-500 mt-1">
            即將刪除第 #{{{{ deletingRecord.id }}}} 筆案件（{{{{ deletingRecord['姓名'] }}}}，{{{{ deletingRecord['身腔調別'] }}}} {{{{ deletingRecord['級別'] }}}}）。
          </p>
        </div>
        <div class="flex items-center justify-center space-x-2 pt-2">
          <button @click="deletingRecord = null" class="px-4 py-2 text-xs font-medium bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-xl transition">
            取消
          </button>
          <button @click="executeDelete" class="px-5 py-2 text-xs font-bold bg-rose-600 hover:bg-rose-700 text-white rounded-xl shadow-md shadow-rose-600/20 transition">
            確定刪除
          </button>
        </div>
      </div>
    </div>

    <!-- 4. Toast 通知 -->
    <div class="fixed bottom-5 right-5 z-50 space-y-2 pointer-events-none">
      <div v-for="toast in toasts" :key="toast.id"
        class="pointer-events-auto px-4 py-3 rounded-xl shadow-lg border text-xs font-medium flex items-center space-x-2 transition-all transform animate-in slide-in-from-bottom duration-200"
        :class="{{
          'bg-emerald-800 text-emerald-100 border-emerald-700 shadow-emerald-900/20': toast.type === 'success',
          'bg-rose-800 text-rose-100 border-rose-700 shadow-rose-900/20': toast.type === 'error',
          'bg-slate-800 text-slate-100 border-slate-700 shadow-slate-900/20': toast.type === 'info'
        }}">
        <i class="fa-solid text-sm"
          :class="{{
            'fa-circle-check text-emerald-400': toast.type === 'success',
            'fa-circle-xmark text-rose-400': toast.type === 'error',
            'fa-circle-info text-teal-400': toast.type === 'info'
          }}"></i>
        <span>{{{{ toast.message }}}}</span>
      </div>
    </div>

  </div>

  <!-- 內嵌預設假資料 (100 筆) -->
  <script id="default-data" type="application/json">
    {json_data}
  </script>

  <script>
    const {{ createApp, ref, computed, onMounted }} = Vue;

    createApp({{
      setup() {{
        // 預設資料
        const defaultRaw = JSON.parse(document.getElementById('default-data').textContent);
        const records = ref([]);
        const summary = ref({{
          total_records: 0,
          normal_records: 0,
          total_issues: 0,
          duplicate_records: 0,
          downgrade_records: 0,
          amount_error_records: 0,
          id_error_records: 0,
          date_error_records: 0
        }});

        // 搜尋與篩選狀態
        const searchKeyword = ref('');
        const activeFilterType = ref('all'); // all | duplicate | downgrade | issues | normal | other_issues
        const filterAgency = ref('');
        const filterCategory = ref('');
        const filterDialect = ref('');
        const filterLevel = ref('');
        const filterYear = ref('');

        // 排序狀態
        const sortField = ref('id');
        const sortAsc = ref(true);

        // 分頁狀態
        const currentPage = ref(1);
        const pageSize = ref(25);

        // 視窗狀態
        const inspectingRecord = ref(null);
        const editingRecord = ref(null);
        const isCreating = ref(false);
        const deletingRecord = ref(null);
        const fileInput = ref(null);

        // Toast 訊息
        const toasts = ref([]);
        function showToast(message, type = 'success') {{
          const id = Date.now();
          toasts.value.push({{ id, message, type }});
          setTimeout(() => {{
            toasts.value = toasts.value.filter(t => t.id !== id);
          }}, 3500);
        }}

        // 級別階層權重
        const LEVEL_RANK = {{
          '基礎級': 1, '初級': 2, '中級': 3, '中高級': 4, '高級': 5
        }};

        // 標準獎勵金對照
        const REWARD_TABLE = {{
          '學生': {{ '基礎級': 1000, '初級': 2000, '中級': 3000, '中高級': 4000, '高級': 10000 }},
          '公教人員': {{ '基礎級': 800, '初級': 1800, '中級': 2800, '中高級': 3800, '高級': 10000 }},
          '民眾': {{ '基礎級': 800, '初級': 1800, '中級': 2800, '中高級': 3800, '高級': 10000 }},
        }};

        const DIALECT_CODE_MAP = {{
          '四縣': '01', '海陸': '02', '大埔': '03', '饒平': '04', '詔安': '05'
        }};
        const LEVEL_CODE_MAP = {{
          '基礎級': '01', '初級': '02', '中級': '03', '中高級': '04', '高級': '05'
        }};

        function getStandardReward(category, level) {{
          const cat = category || '民眾';
          const lvl = level || '初級';
          return REWARD_TABLE[cat]?.[lvl] || 0;
        }}

        // 身分證字號檢核
        function isIdValid(idStr) {{
          if (!idStr || typeof idStr !== 'string') return false;
          const clean = idStr.trim().toUpperCase();
          if (!/^[A-Z][1289]\d{{8}}$/.test(clean)) return false;
          const letterMap = {{
            'A': 10, 'B': 11, 'C': 12, 'D': 13, 'E': 14, 'F': 15, 'G': 16, 'H': 17,
            'I': 34, 'J': 18, 'K': 19, 'L': 20, 'M': 21, 'N': 22, 'O': 35, 'P': 23,
            'Q': 24, 'R': 25, 'S': 26, 'T': 27, 'U': 28, 'V': 29, 'W': 32, 'X': 30,
            'Y': 31, 'Z': 33
          }};
          const n = letterMap[clean[0]];
          const n1 = Math.floor(n / 10);
          const n2 = n % 10;
          const digits = clean.slice(1).split('').map(Number);
          const weights = [8, 7, 6, 5, 4, 3, 2, 1];
          let sum = n1 * 1 + n2 * 9;
          for (let i = 0; i < 8; i++) {{
            sum += digits[i] * weights[i];
          }}
          const checkDigit = (10 - (sum % 10)) % 10;
          return checkDigit === digits[8];
        }}

        function parseDate(dateStr) {{
          if (!dateStr) return null;
          const clean = String(dateStr).trim().replace(/-/g, '/');
          const parts = clean.split('/');
          if (parts.length >= 3) {{
            return new Date(parseInt(parts[0]), parseInt(parts[1]) - 1, parseInt(parts[2]));
          }}
          return null;
        }}

        // 純 JavaScript 稽核分析引擎
        function performAudit(list) {{
          for (const rec of list) {{
            rec.audit = {{
              status: 'normal',
              has_issues: false,
              is_duplicate: false,
              is_downgrade: false,
              is_amount_error: false,
              is_id_error: false,
              is_date_error: false,
              issues: []
            }};

            // 1. 單筆獨立驗證
            const idCard = String(rec['身分證字號'] || '').trim();
            const category = String(rec['人員區分'] || '').trim();
            const level = String(rec['級別'] || '').trim();
            const reward = Number(rec['獎勵金額']) || 0;
            const examDate = String(rec['測驗日期'] || '').trim();
            const logDate = String(rec['登載日期'] || '').trim();

            if (!isIdValid(idCard)) {{
              rec.audit.is_id_error = true;
              rec.audit.issues.push({{
                type: 'id_card',
                severity: 'error',
                title: '身分證號檢核異常',
                message: `身分證字號 [${{idCard}}] 不符合中華民國檢核碼演算規則。`,
                related_ids: []
              }});
            }}

            const expectedReward = getStandardReward(category, level);
            if (expectedReward > 0 && reward !== expectedReward) {{
              rec.audit.is_amount_error = true;
              rec.audit.issues.push({{
                type: 'amount',
                severity: 'warning',
                title: '獎勵金額不符標準',
                message: `身分 [${{category}}] 報考 [${{level}}] 標準獎勵金應為 NT$${{expectedReward.toLocaleString()}}，實際填報為 NT$${{reward.toLocaleString()}}。`,
                related_ids: []
              }});
            }}

            const edt = parseDate(examDate);
            const ldt = parseDate(logDate);
            if (edt && ldt && ldt < edt) {{
              rec.audit.is_date_error = true;
              rec.audit.issues.push({{
                type: 'date_logic',
                severity: 'error',
                title: '時序邏輯異常',
                message: `登載日期 (${{logDate}}) 早於測驗日期 (${{examDate}})，不合常理。`,
                related_ids: []
              }});
            }}
          }}

          // 2. 跨案件稽核 (依身分證字號分組)
          const groups = {{}};
          for (const rec of list) {{
            const id = String(rec['身分證字號'] || '').trim().toUpperCase();
            if (!id) continue;
            if (!groups[id]) groups[id] = [];
            groups[id].push(rec);
          }}

          for (const [id, grp] of Object.entries(groups)) {{
            if (grp.length < 2) continue;

            // 2.1 疑似重複申請
            for (let i = 0; i < grp.length; i++) {{
              for (let j = i + 1; j < grp.length; j++) {{
                const r1 = grp[i];
                const r2 = grp[j];
                const d1 = String(r1['身腔調別'] || '').trim();
                const d2 = String(r2['身腔調別'] || '').trim();
                const l1 = String(r1['級別'] || '').trim();
                const l2 = String(r2['級別'] || '').trim();
                const y1 = String(r1['認證年度'] || r1['預算年度'] || '').trim();
                const y2 = String(r2['認證年度'] || r2['預算年度'] || '').trim();
                const ag1 = String(r1['申請機關單位'] || '').trim();
                const ag2 = String(r2['申請機關單位'] || '').trim();

                let isDup = false;
                let msg1 = '';
                let msg2 = '';

                if (d1 && d2 && d1 === d2 && l1 && l2 && l1 === l2) {{
                  isDup = true;
                  if (y1 === y2 && ag1 !== ag2) {{
                    msg1 = `與第 #${{r2.id}} 筆 (${{ag2}}, ${{y2}}年度) 衝突：同年度跨機關重複送件請領【${{d1}} ${{l1}}】獎勵金！`;
                    msg2 = `與第 #${{r1.id}} 筆 (${{ag1}}, ${{y1}}年度) 衝突：同年度跨機關重複送件請領【${{d1}} ${{l1}}】獎勵金！`;
                  }} else if (y1 !== y2) {{
                    msg1 = `與第 #${{r2.id}} 筆 (${{ag2}}, ${{y2}}年度) 衝突：跨年度重複請領相同【${{d1}} ${{l1}}】獎勵金！`;
                    msg2 = `與第 #${{r1.id}} 筆 (${{ag1}}, ${{y1}}年度) 衝突：跨年度重複請領相同【${{d1}} ${{l1}}】獎勵金！`;
                  }} else {{
                    msg1 = `與第 #${{r2.id}} 筆 (${{ag2}}) 衝突：重複送件請領相同【${{d1}} ${{l1}}】獎勵金！`;
                    msg2 = `與第 #${{r1.id}} 筆 (${{ag1}}) 衝突：重複送件請領相同【${{d1}} ${{l1}}】獎勵金！`;
                  }}
                }} else if (y1 && y2 && y1 === y2 && l1 && l2 && l1 === l2) {{
                  isDup = true;
                  msg1 = `與第 #${{r2.id}} 筆 (${{ag2}}) 衝突：同年度重複請領【${{l1}}】獎勵金！`;
                  msg2 = `與第 #${{r1.id}} 筆 (${{ag1}}) 衝突：同年度重複請領【${{l1}}】獎勵金！`;
                }}

                if (isDup) {{
                  r1.audit.is_duplicate = true;
                  r1.audit.issues.push({{
                    type: 'duplicate',
                    severity: 'error',
                    title: '🚨 疑似重複申請獎勵金',
                    message: msg1,
                    related_ids: [r2.id]
                  }});
                  r2.audit.is_duplicate = true;
                  r2.audit.issues.push({{
                    type: 'duplicate',
                    severity: 'error',
                    title: '🚨 疑似重複申請獎勵金',
                    message: msg2,
                    related_ids: [r1.id]
                  }});
                }}
              }}
            }}

            // 2.2 高級後申請低級 (降級違規)
            const sortedGrp = [...grp].sort((a, b) => {{
              const yA = parseInt(a['認證年度'] || a['預算年度'] || 0);
              const yB = parseInt(b['認證年度'] || b['預算年度'] || 0);
              if (yA !== yB) return yA - yB;
              const edA = parseDate(a['測驗日期']) || 0;
              const edB = parseDate(b['測驗日期']) || 0;
              return edA - edB;
            }});

            for (let idx = 0; idx < sortedGrp.length; idx++) {{
              const curr = sortedGrp[idx];
              const currRank = LEVEL_RANK[curr['級別']] || 0;
              if (currRank === 0) continue;

              for (let pIdx = 0; pIdx < idx; pIdx++) {{
                const prev = sortedGrp[pIdx];
                const prevRank = LEVEL_RANK[prev['級別']] || 0;
                if (prevRank > currRank) {{
                  const prevY = prev['認證年度'] || prev['預算年度'] || '';
                  const prevAg = prev['申請機關單位'] || '';
                  const currY = curr['認證年度'] || curr['預算年度'] || '';

                  curr.audit.is_downgrade = true;
                  curr.audit.issues.push({{
                    type: 'downgrade',
                    severity: 'error',
                    title: '⚠️ 高級後申請低級（降級違規）',
                    message: `申請人先前已於第 #${{prev.id}} 筆 (${{prevAg}}, ${{prevY}}年度) 取得較高級別【${{prev['級別']}}】，後續又於 ${{currY}}年度申領較低級別【${{curr['級別']}}】，違反「取得較高級別後不得再申請次級別獎勵」之要點規定！`,
                    related_ids: [prev.id]
                  }});

                  prev.audit.issues.push({{
                    type: 'downgrade_reference',
                    severity: 'warning',
                    title: '📌 曾取得高級之參照紀錄',
                    message: `此筆【${{prev['級別']}}】為後續第 #${{curr.id}} 筆違規申請低級【${{curr['級別']}}】之比對基準案件。`,
                    related_ids: [curr.id]
                  }});
                }}
              }}
            }}
          }}

          // 3. 匯總狀態
          let normalCount = 0;
          let dupCount = 0;
          let downCount = 0;
          let amountCount = 0;
          let idCount = 0;
          let dateCount = 0;
          let issuesTotal = 0;

          for (const rec of list) {{
            const audit = rec.audit;
            const seen = new Set();
            audit.issues = audit.issues.filter(i => {{
              const k = i.type + '_' + (i.related_ids || []).sort().join(',');
              if (seen.has(k)) return false;
              seen.add(k);
              return true;
            }});

            const hasError = audit.issues.some(i => i.severity === 'error');
            const hasWarn = audit.issues.some(i => i.severity === 'warning');

            if (hasError) {{
              audit.status = 'error';
              audit.has_issues = true;
            }} else if (hasWarn) {{
              audit.status = 'warning';
              audit.has_issues = true;
            }} else {{
              audit.status = 'normal';
              audit.has_issues = false;
            }}

            if (!audit.has_issues) normalCount++;
            else issuesTotal++;

            if (audit.is_duplicate) dupCount++;
            if (audit.is_downgrade) downCount++;
            if (audit.is_amount_error) amountCount++;
            if (audit.is_id_error) idCount++;
            if (audit.is_date_error) dateCount++;
          }}

          summary.value = {{
            total_records: list.length,
            normal_records: normalCount,
            total_issues: issuesTotal,
            duplicate_records: dupCount,
            downgrade_records: downCount,
            amount_error_records: amountCount,
            id_error_records: idCount,
            date_error_records: dateCount
          }};
        }}

        // 載入預設資料
        function resetToDefault() {{
          records.value = JSON.parse(JSON.stringify(defaultRaw));
          performAudit(records.value);
          showToast('已重置為預設測試資料 (100 筆)', 'info');
        }}

        // 處理 CSV 檔案上傳
        function handleFileUpload(e) {{
          const file = e.target.files?.[0];
          if (!file) return;
          const reader = new FileReader();
          reader.onload = (evt) => {{
            try {{
              const text = evt.target.result;
              const lines = text.split(/\\r?\\n/).filter(Boolean);
              if (lines.length <= 1) {{
                showToast('CSV 檔案無有效資料', 'error');
                return;
              }}
              const parsed = [];
              for (let i = 1; i < lines.length; i++) {{
                // 簡易逗號切割 (支援雙引號)
                const row = lines[i].split(',').map(s => s.replace(/^"(.*)"$/, '$1').trim());
                if (row.length >= 10) {{
                  parsed.push({{
                    id: i,
                    申請機關單位: row[0] || '',
                    職稱: row[1] || '',
                    人員區分: row[2] || '',
                    姓名: row[3] || '',
                    身分證字號: row[4] || '',
                    身腔調別: row[5] || '',
                    腔調編號: row[6] || '',
                    級別: row[7] || '',
                    級別編號: row[8] || '',
                    獎勵金額: parseInt(row[9]) || 0,
                    預算年度: row[10] || '',
                    認證年度: row[11] || '',
                    登載日期: row[12] || '',
                    測驗日期: row[13] || '',
                    備註: row[14] || ''
                  }});
                }}
              }}
              records.value = parsed;
              performAudit(records.value);
              showToast(`成功載入 ${{parsed.length}} 筆自訂案件！`, 'success');
            }} catch (err) {{
              showToast('解析 CSV 檔案失敗', 'error');
            }}
          }};
          reader.readAsText(file, 'utf-8');
          e.target.value = '';
        }}

        // 匯出 CSV (含 UTF-8 BOM 避免 Excel 亂碼)
        function exportCsv() {{
          const headers = [
            '申請機關單位', '職稱', '人員區分', '姓名', '身分證字號',
            '身腔調別', '編號', '級別', '編號', '獎勵金額',
            '預算年度', '認證年度', '登載日期', '測驗日期', '備註', '稽核結果說明'
          ];
          const lines = [headers.join(',')];
          for (const r of records.value) {{
            const auditMsg = (r.audit?.issues || []).map(i => `[${{i.title}}] ${{i.message}}`).join('; ') || '合格無異常';
            const row = [
              r['申請機關單位'], r['職稱'], r['人員區分'], r['姓名'], r['身分證字號'],
              r['身腔調別'], r['腔調編號'], r['級別'], r['級別編號'], r['獎勵金額'],
              r['預算年度'], r['認證年度'], r['登載日期'], r['測驗日期'], r['備註'],
              `"${{auditMsg.replace(/"/g, '""')}}"`
            ];
            lines.push(row.join(','));
          }}
          const blob = new Blob(['\\uFEFF' + lines.join('\\n')], {{ type: 'text/csv;charset=utf-8;' }});
          const url = URL.createObjectURL(blob);
          const link = document.createElement('a');
          link.href = url;
          link.download = `客語認證獎勵金稽核清冊_${{new Date().toISOString().slice(0, 10)}}.csv`;
          link.click();
          URL.revokeObjectURL(url);
          showToast('已匯出稽核清冊 CSV 檔案', 'success');
        }}

        // 下拉選單不重複清單
        const uniqueAgencies = computed(() => {{
          const set = new Set();
          records.value.forEach(r => {{ if (r['申請機關單位']) set.add(r['申請機關單位']); }});
          return Array.from(set).sort();
        }});

        const uniqueYears = computed(() => {{
          const set = new Set();
          records.value.forEach(r => {{
            const y = r['認證年度'] || r['預算年度'];
            if (y) set.add(y);
          }});
          return Array.from(set).sort().reverse();
        }});

        const hasFilters = computed(() => {{
          return Boolean(searchKeyword.value || activeFilterType.value !== 'all' || filterAgency.value || filterCategory.value || filterDialect.value || filterLevel.value || filterYear.value);
        }});

        function clearAllFilters() {{
          searchKeyword.value = '';
          activeFilterType.value = 'all';
          filterAgency.value = '';
          filterCategory.value = '';
          filterDialect.value = '';
          filterLevel.value = '';
          filterYear.value = '';
          currentPage.value = 1;
        }}

        function setFilterType(type) {{
          activeFilterType.value = type;
          currentPage.value = 1;
        }}

        // 篩選後資料
        const filteredRecords = computed(() => {{
          let list = records.value;

          if (searchKeyword.value.trim()) {{
            const kw = searchKeyword.value.trim().toLowerCase();
            list = list.filter(r => {{
              return (
                (r['姓名'] && r['姓名'].toLowerCase().includes(kw)) ||
                (r['身分證字號'] && r['身分證字號'].toLowerCase().includes(kw)) ||
                (r['申請機關單位'] && r['申請機關單位'].toLowerCase().includes(kw)) ||
                (r['備註'] && r['備註'].toLowerCase().includes(kw)) ||
                (r['職稱'] && r['職稱'].toLowerCase().includes(kw))
              );
            }});
          }}

          if (activeFilterType.value === 'duplicate') {{
            list = list.filter(r => r.audit?.is_duplicate);
          }} else if (activeFilterType.value === 'downgrade') {{
            list = list.filter(r => r.audit?.is_downgrade);
          }} else if (activeFilterType.value === 'issues') {{
            list = list.filter(r => r.audit?.has_issues);
          }} else if (activeFilterType.value === 'normal') {{
            list = list.filter(r => !r.audit?.has_issues);
          }} else if (activeFilterType.value === 'other_issues') {{
            list = list.filter(r => r.audit?.is_amount_error || r.audit?.is_id_error || r.audit?.is_date_error);
          }}

          if (filterAgency.value) {{
            list = list.filter(r => r['申請機關單位'] === filterAgency.value);
          }}
          if (filterCategory.value) {{
            list = list.filter(r => r['人員區分'] === filterCategory.value);
          }}
          if (filterDialect.value) {{
            list = list.filter(r => r['身腔調別'] === filterDialect.value);
          }}
          if (filterLevel.value) {{
            list = list.filter(r => r['級別'] === filterLevel.value);
          }}
          if (filterYear.value) {{
            list = list.filter(r => (r['認證年度'] === filterYear.value || r['預算年度'] === filterYear.value));
          }}

          const field = sortField.value;
          const asc = sortAsc.value;
          list = [...list].sort((a, b) => {{
            let va = a[field] ?? '';
            let vb = b[field] ?? '';
            if (field === 'id' || field === '獎勵金額') {{
              va = Number(va) || 0;
              vb = Number(vb) || 0;
            }}
            if (va < vb) return asc ? -1 : 1;
            if (va > vb) return asc ? 1 : -1;
            return 0;
          }});

          return list;
        }});

        const totalPages = computed(() => {{
          return Math.ceil(filteredRecords.value.length / pageSize.value) || 1;
        }});

        const paginatedRecords = computed(() => {{
          if (pageSize.value >= 99999) return filteredRecords.value;
          const start = (currentPage.value - 1) * pageSize.value;
          return filteredRecords.value.slice(start, start + pageSize.value);
        }});

        const pageStart = computed(() => {{
          if (filteredRecords.value.length === 0) return 0;
          return (currentPage.value - 1) * pageSize.value + 1;
        }});

        const pageEnd = computed(() => {{
          const end = currentPage.value * pageSize.value;
          return Math.min(end, filteredRecords.value.length);
        }});

        function toggleSort(field) {{
          if (sortField.value === field) {{
            sortAsc.value = !sortAsc.value;
          }} else {{
            sortField.value = field;
            sortAsc.value = true;
          }}
        }}

        function getSortIcon(field) {{
          if (sortField.value !== field) return 'fa-sort text-slate-300';
          return sortAsc.value ? 'fa-sort-up text-teal-600' : 'fa-sort-down text-teal-600';
        }}

        function formatMoney(num) {{
          if (!num && num !== 0) return '0';
          return Number(num).toLocaleString('zh-TW');
        }}

        function hasIssueType(rec, type) {{
          return Boolean(rec.audit?.issues?.some(i => i.type === type));
        }}

        function getRecordById(id) {{
          return records.value.find(r => r.id === Number(id));
        }}

        function inspectConflict(rec) {{
          inspectingRecord.value = rec;
        }}

        function openCreateModal() {{
          isCreating.value = true;
          editingRecord.value = {{
            申請機關單位: uniqueAgencies.value[0] || '新竹縣竹東鎮公所',
            職稱: '課員',
            人員區分: '民眾',
            姓名: '',
            身分證字號: '',
            身腔調別: '四縣',
            腔調編號: '01',
            級別: '初級',
            級別編號: '02',
            獎勵金額: 1800,
            預算年度: '113',
            認證年度: '113',
            登載日期: new Date().toISOString().slice(0, 10).replace(/-/g, '/'),
            測驗日期: '2024/09/07',
            備註: '初次報考通過'
          }};
        }}

        function openEditModal(rec) {{
          if (!rec) return;
          isCreating.value = false;
          inspectingRecord.value = null;
          editingRecord.value = JSON.parse(JSON.stringify(rec));
        }}

        function onLevelChange() {{
          autoFillLevelCode();
          autoFillReward();
        }}

        function autoFillDialectCode() {{
          const d = editingRecord.value?.['身腔調別'];
          if (d && DIALECT_CODE_MAP[d]) {{
            editingRecord.value['腔調編號'] = DIALECT_CODE_MAP[d];
          }}
        }}

        function autoFillLevelCode() {{
          const l = editingRecord.value?.['級別'];
          if (l && LEVEL_CODE_MAP[l]) {{
            editingRecord.value['級別編號'] = LEVEL_CODE_MAP[l];
          }}
        }}

        function autoFillReward() {{
          if (!editingRecord.value) return;
          const cat = editingRecord.value['人員區分'];
          const lvl = editingRecord.value['級別'];
          const expected = getStandardReward(cat, lvl);
          if (expected > 0) {{
            editingRecord.value['獎勵金額'] = expected;
          }}
        }}

        function saveEditingRecord() {{
          if (!editingRecord.value) return;

          if (isCreating.value) {{
            const newId = Math.max(...records.value.map(r => r.id), 0) + 1;
            const newRec = {{
              id: newId,
              ...editingRecord.value
            }};
            records.value.push(newRec);
            performAudit(records.value);
            showToast(`成功新增案件 #${{newId}}`, 'success');
          }} else {{
            const idx = records.value.findIndex(r => r.id === editingRecord.value.id);
            if (idx !== -1) {{
              records.value[idx] = {{ ...editingRecord.value }};
              performAudit(records.value);
              showToast(`案件 #${{editingRecord.value.id}} 已更新`, 'success');
            }}
          }}
          editingRecord.value = null;
        }}

        function confirmDelete(rec) {{
          deletingRecord.value = rec;
        }}

        function executeDelete() {{
          if (!deletingRecord.value) return;
          const id = deletingRecord.value.id;
          records.value = records.value.filter(r => r.id !== id);
          performAudit(records.value);
          showToast(`已刪除案件 #${{id}}`, 'info');
          deletingRecord.value = null;
        }}

        onMounted(() => {{
          resetToDefault();
        }});

        return {{
          records,
          summary,
          searchKeyword,
          activeFilterType,
          filterAgency,
          filterCategory,
          filterDialect,
          filterLevel,
          filterYear,
          uniqueAgencies,
          uniqueYears,
          hasFilters,
          clearAllFilters,
          setFilterType,
          sortField,
          sortAsc,
          toggleSort,
          getSortIcon,
          currentPage,
          pageSize,
          totalPages,
          filteredRecords,
          paginatedRecords,
          pageStart,
          pageEnd,
          formatMoney,
          getStandardReward,
          isIdValid,
          hasIssueType,
          getRecordById,
          inspectingRecord,
          inspectConflict,
          editingRecord,
          isCreating,
          openCreateModal,
          openEditModal,
          onLevelChange,
          autoFillDialectCode,
          autoFillLevelCode,
          autoFillReward,
          saveEditingRecord,
          deletingRecord,
          confirmDelete,
          executeDelete,
          toasts,
          fileInput,
          handleFileUpload,
          exportCsv,
          resetToDefault
        }};
      }}
    }}).mount('#app');
  </script>
</body>
</html>
'''
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"成功建置 {output_file}！包含 {len(records)} 筆預設資料。")

if __name__ == '__main__':
    build()
