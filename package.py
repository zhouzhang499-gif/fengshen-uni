import os
import zipfile

def zip_project(source_dir, output_filename):
    # 排出的目录和文件
    EXCLUDES = {
        'node_modules', '.git', '.idea', '.vscode', 'dist', 'unpackage', 
        '__pycache__', '.env', 'package-lock.json', 'yarn.lock'
    }
    
    with zipfile.ZipFile(output_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(source_dir):
            # 修改 dirs 列表以跳过排除的目录
            dirs[:] = [d for d in dirs if d not in EXCLUDES]
            
            for file in files:
                if file in EXCLUDES or file.endswith('.log') or file.endswith('.zip'):
                    continue
                    
                file_path = os.path.join(root, file)
                # 计算相对路径，保持目录结构
                arcname = os.path.relpath(file_path, source_dir)
                
                print(f"Adding: {arcname}")
                zipf.write(file_path, arcname)

if __name__ == "__main__":
    # 当前目录
    source = os.getcwd()
    # 输出到桌面
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    output = os.path.join(desktop, "DaoYou_Source_Code.zip")
    
    print(f"Start packing to {output}...")
    zip_project(source, output)
    print("Done!")
