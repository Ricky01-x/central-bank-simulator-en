import re
import os

def extract_add_log_messages(file_path):
    """
    提取app.py中所有add_log函數後面的中文句子
    """
    if not os.path.exists(file_path):
        print(f"❌ 檔案不存在: {file_path}")
        return []
    
    # 讀取檔案內容
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
    except Exception as e:
        print(f"❌ 讀取檔案錯誤: {e}")
        return []
    
    # 正則表達式匹配add_log的模式
    patterns = [
        # 匹配 add_log("中文內容")
        r'add_log\s*\(\s*["\']([^"\']*)["\']',
        # 匹配 add_log(f"中文內容{變數}")  
        r'add_log\s*\(\s*f["\']([^"\']*)["\']',
        # 匹配多行的add_log
        r'add_log\s*\(\s*["\']([^"\']*?)["\']',
    ]
    
    found_messages = []
    line_numbers = []
    
    # 按行分析，獲取行號
    lines = content.split('\n')
    for i, line in enumerate(lines, 1):
        # 檢查這行是否包含add_log
        if 'add_log(' in line:
            for pattern in patterns:
                matches = re.findall(pattern, line)
                for match in matches:
                    # 檢查是否包含中文字符
                    if contains_chinese(match):
                        found_messages.append({
                            'line_number': i,
                            'line_content': line.strip(),
                            'message': match,
                            'is_f_string': 'f"' in line or "f'" in line
                        })
    
    return found_messages

def contains_chinese(text):
    """
    檢查文本是否包含中文字符
    """
    chinese_pattern = re.compile(r'[\u4e00-\u9fff]+')
    return bool(chinese_pattern.search(text))

def generate_translation_mapping(messages):
    """
    生成翻譯對照表
    """
    translation_map = {}
    
    # 常見的翻譯對照
    common_translations = {
        # 遊戲狀態
        '遊戲開始！所有央行行長就位': 'Game Started! All Central Bank Governors in Position',
        '進入第': 'Entering Quarter ',
        '季': '',
        '遊戲結束': 'Game Ended',
        '最終排名公佈': 'Final Rankings Announced',
        
        # 國家名稱
        '美國': 'USA',
        '中國': 'China', 
        '日本': 'Japan',
        '台灣': 'Taiwan',
        '巴西': 'Brazil',
        '沙烏地阿拉伯': 'Saudi Arabia',
        
        # 政策動作
        '調整利率至': 'Adjusted Interest Rate to ',
        '調整存款準備金率至': 'Adjusted Reserve Ratio to ',
        '增加政府支出': 'Increased Government Spending',
        '削減政府支出': 'Reduced Government Spending',
        '實施量化寬鬆': 'Implemented Quantitative Easing',
        '實施量化緊縮': 'Implemented Quantitative Tightening',
        '緊急普發現金': 'Emergency Cash Distribution',
        '使用': 'Used ',
        '技能': ' Skill',
        
        # 事件
        '觸發全球事件': 'Global Event Triggered: ',
        '發生國家事件': 'Country Event Occurred: ',
        '股市泡沫破裂': 'Stock Market Bubble Burst',
        '油價波動': 'Oil Price Fluctuation',
        
        # 經濟指標
        'GDP': 'GDP',
        '通膨': 'Inflation',
        '失業率': 'Unemployment',
        '信心': 'Confidence',
        '上升': 'Increased',
        '下降': 'Decreased',
        '至': 'to ',
        '%': '%',
        
        # 其他
        '玩家': 'Player ',
        '離開遊戲': 'Left the Game',
        '加入遊戲': 'Joined the Game',
        '重新連線': 'Reconnected',
        '失去連線': 'Disconnected'
    }
    
    # 為每個找到的消息生成翻譯建議
    for msg_info in messages:
        original = msg_info['message']
        
        # 先嘗試直接匹配
        if original in common_translations:
            translation_map[original] = common_translations[original]
        else:
            # 生成基礎翻譯建議
            suggested_translation = translate_message(original, common_translations)
            translation_map[original] = suggested_translation
    
    return translation_map

def translate_message(message, common_translations):
    """
    根據常見翻譯對照表生成翻譯建議
    """
    result = message
    
    # 按長度降序排列，避免短詞覆蓋長詞
    sorted_translations = sorted(common_translations.items(), 
                                key=lambda x: len(x[0]), 
                                reverse=True)
    
    for chinese, english in sorted_translations:
        result = result.replace(chinese, english)
    
    # 如果還有中文字符，標記為需要手動翻譯
    if contains_chinese(result):
        result = f"[NEED_TRANSLATION] {result}"
    
    return result

def save_results(messages, translation_map, output_dir):
    """
    保存結果到檔案
    """
    # 創建輸出目錄
    os.makedirs(output_dir, exist_ok=True)
    
    # 保存提取的消息列表
    messages_file = os.path.join(output_dir, 'extracted_messages.txt')
    with open(messages_file, 'w', encoding='utf-8') as f:
        f.write("=" * 50 + "\n")
        f.write("📋 提取到的add_log中文消息\n")
        f.write("=" * 50 + "\n\n")
        
        for i, msg in enumerate(messages, 1):
            f.write(f"【{i}】行號: {msg['line_number']}\n")
            f.write(f"原始碼: {msg['line_content']}\n")
            f.write(f"消息內容: {msg['message']}\n")
            f.write(f"是否為f-string: {'是' if msg['is_f_string'] else '否'}\n")
            f.write("-" * 30 + "\n")
    
    # 保存翻譯對照表
    translation_file = os.path.join(output_dir, 'translation_mapping.txt')
    with open(translation_file, 'w', encoding='utf-8') as f:
        f.write("=" * 50 + "\n")
        f.write("🌐 中英文翻譯對照表\n")
        f.write("=" * 50 + "\n\n")
        
        for chinese, english in translation_map.items():
            f.write(f"'{chinese}' -> '{english}'\n")
    
    # 生成Python替換腳本
    replace_script = os.path.join(output_dir, 'replace_script.py')
    with open(replace_script, 'w', encoding='utf-8') as f:
        f.write('# -*- coding: utf-8 -*-\n')
        f.write('"""\n')
        f.write('自動替換app.py中add_log的中文內容\n')
        f.write('"""\n\n')
        
        f.write('import re\n\n')
        
        f.write('# 翻譯對照字典\n')
        f.write('TRANSLATION_MAP = {\n')
        for chinese, english in translation_map.items():
            f.write(f'    "{chinese}": "{english}",\n')
        f.write('}\n\n')
        
        f.write('''
def replace_add_log_messages(file_path, output_path=None):
    """
    替換app.py中add_log的中文內容
    """
    if output_path is None:
        output_path = file_path.replace('.py', '_english.py')
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 替換add_log中的中文
    for chinese, english in TRANSLATION_MAP.items():
        # 處理普通字符串
        content = content.replace(f'add_log("{chinese}")', f'add_log("{english}")')
        content = content.replace(f"add_log('{chinese}')", f"add_log('{english}')")
        
        # 處理f-string中的固定部分
        content = re.sub(
            rf'add_log\\(f"([^"]*){re.escape(chinese)}([^"]*)"\\)',
            lambda m: f'add_log(f"{m.group(1)}{english}{m.group(2)}")',
            content
        )
    
    # 保存結果
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ 翻譯完成！結果保存到: {output_path}")

if __name__ == "__main__":
    # 替換目標檔案
    app_file = r"C:\\Users\\宥霖\\Desktop\\central_bank_game_english\\app.py"
    replace_add_log_messages(app_file)
''')

def main():
    # 設定檔案路徑
    app_file = r"C:\Users\宥霖\Desktop\central_bank_game_english\app.py"
    output_dir = r"C:\Users\宥霖\Desktop\central_bank_game_english\translation_output"
    
    print("🔍 開始提取add_log中的中文句子...")
    
    # 提取消息
    messages = extract_add_log_messages(app_file)
    
    if not messages:
        print("❌ 沒有找到任何add_log中的中文內容")
        return
    
    print(f"✅ 找到 {len(messages)} 個add_log中文消息")
    
    # 保存結果
    print("💾 保存分析結果...")
    save_results(messages, output_dir)
    
    # 顯示統計資訊和預覽
    print("\n" + "=" * 60)
    print("📊 提取結果統計")
    print("=" * 60)
    
    unique_messages = list(set(msg['message'] for msg in messages))
    f_string_count = sum(1 for msg in messages if msg['is_f_string'])
    
    print(f"📈 基本統計:")
    print(f"  - 總消息數量: {len(messages)} 個")
    print(f"  - 去重後數量: {len(unique_messages)} 個") 
    print(f"  - f-string格式: {f_string_count} 個")
    print(f"  - 普通字符串: {len(messages) - f_string_count} 個")
    
    print(f"\n📋 消息內容預覽 (前10個):")
    for i, msg in enumerate(messages[:10], 1):
        msg_type = "f-string" if msg['is_f_string'] else "普通"
        print(f"  {i:2d}. 行{msg['line_number']:3d} [{msg_type}]: {msg['message']}")
    
    if len(messages) > 10:
        print(f"  ... 還有 {len(messages) - 10} 個消息")
    
    print(f"\n📁 結果已保存到: {output_dir}")
    print(f"📄 生成的檔案:")
    print(f"  - extracted_messages.txt    (詳細列表)")
    print(f"  - messages_simple_list.txt  (純文本列表)")
    print(f"  - analysis_report.txt       (分析報告)")
    
    print(f"\n💡 下一步建議:")
    print(f"  1. 查看 analysis_report.txt 了解消息分類統計")
    print(f"  2. 使用 messages_simple_list.txt 進行翻譯工作")
    print(f"  3. 查看 extracted_messages.txt 了解每個消息的具體位置")

if __name__ == "__main__":
    main()