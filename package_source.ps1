# 封神 AI RPG - 源码打包脚本
# 需要排除的目录和文件模式
$excludes = @(
    "node_modules",
    ".git",
    ".idea",
    ".vscode",
    "dist",
    "unpackage",
    "__pycache__",
    ".env",
    "*.log",
    "npm-debug.log"
)

$source = "C:\Users\15770\Desktop\代码教学\game\fengshen-uni"
$destination = "C:\Users\15770\Desktop\DaoYou_Source_Code.zip"
$tempDir = "$env:TEMP\fengshen-uni-pack"

Write-Host "正在打包源码，请稍候..."

# 清理临时目录
if (Test-Path $tempDir) { Remove-Item $tempDir -Recurse -Force }

# 复制文件并排除不需要的目录/文件
robocopy $source $tempDir /E /XD ($excludes | Where-Object { $_ -notmatch '[\*\.]' }) /XF ($excludes | Where-Object { $_ -match '[\*\.]' }) /NFL /NDL /NJH /NJS /NC /NS /NP | Out-Null

# 压缩临时目录
Compress-Archive -Path "$tempDir\*" -DestinationPath $destination -CompressionLevel Optimal -Force

# 清理临时目录
Remove-Item $tempDir -Recurse -Force

Write-Host "✅ 打包完成！"
Write-Host "文件位置: $destination"
