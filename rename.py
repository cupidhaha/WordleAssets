import os

def decrement_filenames(directory_path):
    # 1. 获取目录下所有文件
    try:
        files = [f for f in os.listdir(directory_path) if os.path.isfile(os.path.join(directory_path, f))]
    except FileNotFoundError:
        print("错误：找不到指定的目录。")
        return

    # 2. 过滤并解析数字文件名，同时记录原始扩展名（如果有）
    # 这里假设文件名是 "1" 或 "1.txt" 这种形式
    file_data = []
    for f in files:
        name_part = os.path.splitext(f)[0]
        extension = os.path.splitext(f)[1]
        if name_part.isdigit():
            file_data.append({
                'original': f,
                'number': int(name_part),
                'ext': extension
            })

    # 3. 核心步骤：按数字从小到大排序
    # 这样减 1 操作时，不会占用尚未处理的较大数字的文件名
    file_data.sort(key=lambda x: x['number'])

    # 4. 执行重命名
    for file_info in file_data:
        old_path = os.path.join(directory_path, file_info['original'])
        new_name = f"{file_info['number'] - 1}{file_info['ext']}"
        new_path = os.path.join(directory_path, new_name)

        if os.path.exists(new_path):
            print(f"警告：无法将 {file_info['original']} 重命名为 {new_name}，目标已存在。")
            continue

        os.rename(old_path, new_path)
        print(f"已重命名: {file_info['original']} -> {new_name}")

# 使用示例
decrement_filenames('./35 97 劝学 荀子/temp')