import csv
import random
import argparse
from pathlib import Path

DEFAULT_OUTPUT = Path(__file__).resolve().parent.parent / "data" / "fake_data.csv"

def generate_tw_id(gender='M', letter=None):
    """
    產生符合中華民國身分證檢核碼規則之虛構身分證字號
    """
    letter_map = {
        'A': 10, 'B': 11, 'C': 12, 'D': 13, 'E': 14, 'F': 15, 'G': 16, 'H': 17,
        'I': 34, 'J': 18, 'K': 19, 'L': 20, 'M': 21, 'N': 22, 'O': 35, 'P': 23,
        'Q': 24, 'R': 25, 'S': 26, 'T': 27, 'U': 28, 'V': 29, 'W': 32, 'X': 30,
        'Y': 31, 'Z': 33
    }
    if not letter:
        # 客語核心生活圈加重權重：J (新竹縣), O (新竹市), K (苗栗縣), H (桃園市), T (屏東縣), E (高雄市)
        letter = random.choices(
            ['J', 'K', 'H', 'O', 'T', 'E', 'A', 'B', 'F'],
            weights=[35, 25, 15, 10, 5, 4, 2, 2, 2]
        )[0]
    val = letter_map[letter]
    n1 = val // 10
    n2 = val % 10

    g_digit = 1 if gender == 'M' else 2
    digits = [g_digit] + [random.randint(0, 9) for _ in range(7)]

    weights = [8, 7, 6, 5, 4, 3, 2, 1]
    total = n1 * 1 + n2 * 9 + sum(d * w for d, w in zip(digits, weights))
    check_digit = (10 - (total % 10)) % 10

    dig_str = ''.join(map(str, digits))
    return f"{letter}{dig_str}{check_digit}"

def generate_data(num_records=100, output_file=DEFAULT_OUTPUT, code_mode='code', include_errors=True, seed=42):
    """
    產生客語檢定記錄假資料
    code_mode:
      - 'code': 第7欄為腔調代碼(01~05)，第9欄為級別代碼(01~05)
      - 'cert': 第7欄為准考證號，第9欄為證書編號
    include_errors:
      - True: 包含重複申請、先高級後低級、金額錯誤、身分證錯誤、日期邏輯錯誤等測試樣本
    """
    headers = [
        '申請機關單位', '職稱', '人員區分', '姓名', '身分證字號',
        '身腔調別', '編號', '級別', '編號', '獎勵金額',
        '預算年度', '認證年度', '登載日期', '測驗日期', '備註'
    ]

    # 腔調與代碼
    dialects = [
        ('四縣', '01'),
        ('海陸', '02'),
        ('大埔', '03'),
        ('饒平', '04'),
        ('詔安', '05')
    ]
    dialect_weights = [45, 35, 8, 7, 5]

    # 級別與代碼
    levels = [
        ('基礎級', '01'),
        ('初級', '02'),
        ('中級', '03'),
        ('中高級', '04'),
        ('高級', '05')
    ]
    level_weights = [25, 40, 20, 10, 5]

    # 獎勵金對照表
    # 公教人員/民眾: 基礎級800/初級1800/中級2800/中高級3800/高級10000
    # 學生: 基礎級1000/初級2000/中級3000/中高級4000/高級10000
    rewards_public_citizen = {
        '基礎級': 800,
        '初級': 1800,
        '中級': 2800,
        '中高級': 3800,
        '高級': 10000
    }
    rewards_student = {
        '基礎級': 1000,
        '初級': 2000,
        '中級': 3000,
        '中高級': 4000,
        '高級': 10000
    }

    categories = ['公教人員', '民眾', '學生']
    cat_weights = [35, 35, 30]

    surnames = ['鍾', '彭', '范', '范姜', '溫', '邱', '羅', '徐', '葉', '鄒', '涂', '廖', '陳', '林', '黃', '張', '李', '吳', '劉', '楊', '謝', '古']
    male_names = ['家豪', '志明', '俊傑', '冠宇', '宇軒', '冠廷', '柏翰', '宗翰', '承翰', '彥廷', '威廷', '廷宇', '國華', '仕榮', '宏銘', '育德', '振瑋', '瑞祥', '慶華', '聖傑', '凱翔', '銘偉', '志偉', '展鵬', '榮基']
    female_names = ['雅婷', '美英', '佩珊', '欣怡', '宜靜', '佳玲', '淑芬', '雅雯', '淑貞', '麗華', '秀英', '敏捷', '慧君', '玉珠', '詠婕', '芸熙', '采潔', '宜萱', '靜宜', '亭妤', '芳瑜', '詩涵', '映潔', '琬婷', '美蘭']

    gov_agencies = [
        '新竹縣政府客家事務局', '新竹縣政府教育局', '新竹縣政府人事處', '新竹縣政府民政處',
        '新竹縣竹東鎮公所', '新竹縣竹北市公所', '新竹縣新埔鎮公所', '新竹縣關西鎮公所',
        '新竹縣芎林鄉公所', '新竹縣北埔鄉公所', '新竹縣峨眉鄉公所', '新竹縣湖口鄉公所',
        '新竹縣橫山鄉公所', '苗栗縣政府文化觀光局', '苗栗縣頭份市公所', '苗栗縣苗栗市公所',
        '苗栗縣公館鄉公所', '苗栗縣銅鑼鄉公所', '苗栗縣南庄鄉公所', '桃園市楊梅區公所',
        '桃園市平鎮區公所', '高雄市美濃區公所'
    ]
    gov_titles = ['課員', '辦事員', '書記', '技士', '技佐', '助理員', '課長', '幹事', '約聘人員', '約僱人員']
    teacher_titles = ['教師', '代理教師', '主任', '校長']

    schools = [
        '新竹縣立竹東國民中學', '新竹縣立自強國民中學', '新竹縣立二重國民中學', '新竹縣立博愛國民中學',
        '新竹縣立新埔國民中學', '新竹縣立竹東國民小學', '新竹縣立大同國民小學', '新竹縣立二重國民小學',
        '新竹縣立新埔國民小學', '新竹縣立北埔國民小學', '國立竹東高級中學', '國立竹北高級中學',
        '國立關西高級中學', '苗栗縣立頭份國民中學', '苗栗縣立公館國民中學', '國立苗栗高級中學',
        '國立聯合大學', '國立中央大學', '國立陽明交通大學'
    ]

    citizen_agencies = [
        '新竹縣竹東鎮公所', '新竹縣竹北市公所', '新竹縣新埔鎮公所', '新竹縣關西鎮公所',
        '新竹縣芎林鄉公所', '新竹縣北埔鄉公所', '新竹縣峨眉鄉公所', '新竹縣湖口鄉公所',
        '新竹縣橫山鄉公所', '苗栗縣頭份市公所', '苗栗縣苗栗市公所', '苗栗縣公館鄉公所',
        '苗栗縣南庄鄉公所', '桃園市楊梅區公所', '桃園市平鎮區公所'
    ]
    citizen_titles = ['無', '無', '無', '自由業', '家管', '自營商', '退休', '服務業', '工']

    remarks_pool = [
        '符合資格，核撥獎勵金',
        '合格證書已驗訖',
        '撥入郵局帳戶',
        '撥入農會帳戶',
        '檢附存摺與證書影本',
        '初次報考通過',
        '同年度跨腔調報考通過',
        '符合獎勵要點核發',
        '',
        '',
        ''
    ]

    exam_schedule = {
        112: {
            '基礎級': [('2023/09/02', '2023/11/15'), ('2023/09/03', '2023/11/15')],
            '初級': [('2023/09/02', '2023/11/15'), ('2023/09/03', '2023/11/15')],
            '中級': [('2023/10/14', '2023/12/20'), ('2023/03/18', '2023/05/25')],
            '中高級': [('2023/10/14', '2023/12/20'), ('2023/03/18', '2023/05/25')],
            '高級': [('2023/10/14', '2023/12/20')]
        },
        113: {
            '基礎級': [('2024/09/07', '2024/11/18'), ('2024/09/08', '2024/11/18')],
            '初級': [('2024/09/07', '2024/11/18'), ('2024/09/08', '2024/11/18')],
            '中級': [('2024/10/05', '2024/12/16'), ('2024/03/16', '2024/05/20')],
            '中高級': [('2024/10/05', '2024/12/16'), ('2024/03/16', '2024/05/20')],
            '高級': [('2024/10/05', '2024/12/16')]
        },
        114: {
            '基礎級': [('2025/09/06', '2025/11/17')],
            '初級': [('2025/09/06', '2025/11/17')],
            '中級': [('2025/10/04', '2025/12/15'), ('2025/03/15', '2025/05/22')],
            '中高級': [('2025/10/04', '2025/12/15'), ('2025/03/15', '2025/05/22')],
            '高級': [('2025/10/04', '2025/12/15')]
        }
    }

    if seed is not None:
        random.seed(seed)

    # 預先定義指定測試案例（含正常前置紀錄與對應之異常紀錄）
    # 案例包含：
    # 1. 彭家豪: 同年度同級別跨機關重複申請
    # 2. 溫淑芬: 跨年度同腔調同級別重複請領
    # 3. 鍾志偉: 先申請高級(112)，隔年才申請初級(113) (降級違規)
    # 4. 范姜玉珠: 先申請中高級(112)，隔年才申請基礎級(113) (降級違規)
    # 5. 羅仕榮: 公教人員初級應為1800，誤填為2000 (金額錯誤)
    # 6. 邱冠宇: 身分證檢核碼故意設錯為9 (證號格式檢核錯誤)
    # 7. 葉佩珊: 登載日期早於測驗日期 (時序邏輯錯誤)
    
    id_peng = "J120034565"      # 彭家豪
    id_wen = "J221145685"       # 溫淑芬
    id_zhong = "J122334451"     # 鍾志偉
    id_fanjiang = "H223344550"  # 范姜玉珠
    id_luo = "K123456706"       # 羅仕榮
    id_ye = "J224466887"        # 葉佩珊
    id_invalid = "J199999999"   # 邱冠宇 (無效檢核碼)

    special_records = {}

    if include_errors:
        # Row 15: 溫淑芬 (112年度 四縣 中級 2800) - 前置正常
        special_records[15] = [
            '新竹縣竹北市公所', '自由業', '民眾', '溫淑芬', id_wen,
            '四縣', '01', '中級', '03', 2800,
            112, 112, '2023/12/20', '2023/10/14', '撥入郵局帳戶'
        ]

        # Row 25: 鍾志偉 (112年度 四縣 高級 10000) - 前置正常
        special_records[25] = [
            '新竹縣立竹東國民中學', '教師', '公教人員', '鍾志偉', id_zhong,
            '四縣', '01', '高級', '05', 10000,
            112, 112, '2023/12/20', '2023/10/14', '符合獎勵要點核發'
        ]

        # Row 35: 范姜玉珠 (112年度 海陸 中高級 4000) - 前置正常
        special_records[35] = [
            '國立竹東高級中學', '學生', '學生', '范姜玉珠', id_fanjiang,
            '海陸', '02', '中高級', '04', 4000,
            112, 112, '2023/12/20', '2023/10/14', '學生證影本已核驗'
        ]

        # Row 42: 彭家豪 (113年度 海陸 初級 1800 竹東鎮公所) - 前置正常
        special_records[42] = [
            '新竹縣竹東鎮公所', '辦事員', '公教人員', '彭家豪', id_peng,
            '海陸', '02', '初級', '02', 1800,
            113, 113, '2024/11/18', '2024/09/07', '符合資格，核撥獎勵金'
        ]

        # Row 50: [錯誤-重複申請] 彭家豪 (113年度 海陸 初級 1800 教育局) - 跨機關同案重複送件
        special_records[50] = [
            '新竹縣政府教育局', '辦事員', '公教人員', '彭家豪', id_peng,
            '海陸', '02', '初級', '02', 1800,
            113, 113, '2024/11/25', '2024/09/07', '申請獎勵金'
        ]

        # Row 60: [錯誤-重複申請] 溫淑芬 (113年度 四縣 中級 2800) - 跨年度同腔調同級別重複請領
        special_records[60] = [
            '新竹縣竹北市公所', '自由業', '民眾', '溫淑芬', id_wen,
            '四縣', '01', '中級', '03', 2800,
            113, 113, '2024/12/16', '2024/10/05', '符合資格，核撥獎勵金'
        ]

        # Row 72: [錯誤-降級申請] 鍾志偉 (113年度 四縣 初級 1800) - 已取得高級，不可再領初級獎勵
        special_records[72] = [
            '新竹縣竹東鎮公所', '教師', '公教人員', '鍾志偉', id_zhong,
            '四縣', '01', '初級', '02', 1800,
            113, 113, '2024/11/18', '2024/09/07', '合格證書已驗訖'
        ]

        # Row 80: [錯誤-降級申請] 范姜玉珠 (113年度 海陸 基礎級 1000) - 已取得中高級，不可再領基礎級獎勵
        special_records[80] = [
            '國立竹東高級中學', '學生', '學生', '范姜玉珠', id_fanjiang,
            '海陸', '02', '基礎級', '01', 1000,
            113, 113, '2024/11/18', '2024/09/07', '學生證影本已核驗'
        ]

        # Row 88: [錯誤-金額錯誤] 羅仕榮 (公教初級誤植為學生之2000)
        special_records[88] = [
            '苗栗縣政府文化觀光局', '課員', '公教人員', '羅仕榮', id_luo,
            '四縣', '01', '初級', '02', 2000,
            113, 113, '2024/11/18', '2024/09/07', '符合資格，核撥獎勵金'
        ]

        # Row 93: [錯誤-身分證檢核錯誤] 邱冠宇 (J199999999 檢核碼錯誤)
        special_records[93] = [
            '新竹縣芎林鄉公所', '無', '民眾', '邱冠宇', id_invalid,
            '海陸', '02', '中級', '03', 2800,
            113, 113, '2024/12/16', '2024/10/05', '檢附存摺與證書影本'
        ]

        # Row 98: [錯誤-時序邏輯錯誤] 葉佩珊 (登載日期2024/08/15 早於 測驗日期2024/10/05)
        special_records[98] = [
            '新竹縣新埔鎮公所', '家管', '民眾', '葉佩珊', id_ye,
            '饒平', '04', '中級', '03', 2800,
            113, 113, '2024/08/15', '2024/10/05', '初次報考通過'
        ]

    rows = []
    for i in range(1, num_records + 1):
        if i in special_records:
            rec = list(special_records[i])
            if code_mode == 'cert':
                # 轉換為准考證與證書編號格式
                rec[6] = f"{rec[10]}{rec[6]}{i:05d}"
                rec[8] = f"客認{rec[11]}{rec[8]}字第{i:04d}號"
            rows.append(rec)
            continue

        category = random.choices(categories, weights=cat_weights)[0]
        gender = random.choice(['M', 'F'])
        
        s_name = random.choice(surnames)
        g_name = random.choice(male_names if gender == 'M' else female_names)
        full_name = s_name + g_name

        id_num = generate_tw_id(gender)

        if category == '公教人員':
            is_school = random.random() < 0.4
            if is_school:
                agency = random.choice(schools)
                title = random.choice(teacher_titles + ['幹事'])
            else:
                agency = random.choice(gov_agencies)
                title = random.choice(gov_titles)
        elif category == '學生':
            agency = random.choice(schools)
            title = '學生'
        else:
            agency = random.choice(citizen_agencies)
            title = random.choice(citizen_titles)

        dialect, dialect_code = random.choices(dialects, weights=dialect_weights)[0]
        level, level_code = random.choices(levels, weights=level_weights)[0]

        if category == '學生':
            reward = rewards_student[level]
        else:
            reward = rewards_public_citizen[level]

        year = random.choices([112, 113, 114], weights=[40, 50, 10])[0]
        cert_year = year
        budget_year = year

        dates = exam_schedule[year][level]
        exam_date, log_date = random.choice(dates)

        if code_mode == 'code':
            first_no = dialect_code
            second_no = level_code
        else:
            first_no = f"{year}{dialect_code}{i:05d}"
            second_no = f"客認{year}{level_code}字第{i:04d}號"

        remark = random.choice(remarks_pool)
        if category == '學生' and random.random() < 0.3:
            remark = '學生證影本已核驗'

        rows.append([
            agency,
            title,
            category,
            full_name,
            id_num,
            dialect,
            first_no,
            level,
            second_no,
            reward,
            budget_year,
            cert_year,
            log_date,
            exam_date,
            remark
        ])

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)

    print(f"已成功產生 {num_records} 筆資料至 '{output_path}' (模式: {code_mode}, 包含異常測試資料: {include_errors})。")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='產生客語檢定記錄假資料')
    parser.add_argument('--count', type=int, default=100, help='產生筆數 (預設: 100)')
    parser.add_argument('--output', type=str, default=str(DEFAULT_OUTPUT), help=f'輸出檔名 (預設: {DEFAULT_OUTPUT})')
    parser.add_argument('--mode', type=str, choices=['code', 'cert'], default='code', help='編號欄位格式: code (01~05代碼) 或 cert (准考證/證書號)')
    parser.add_argument('--no-errors', action='store_true', help='不包含異常測試資料')
    args = parser.parse_args()

    generate_data(
        num_records=args.count,
        output_file=args.output,
        code_mode=args.mode,
        include_errors=not args.no_errors
    )
