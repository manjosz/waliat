<#
.SYNOPSIS
重命名SoloPark项目中的目录，将英文目录名转换为中文目录名
.DESCRIPTION
此脚本用于将SoloPark项目中符合特定英文命名的目录重命名为对应的中文目录名，确保目录结构符合SoloPark规范（根目录英文，分类目录中文）
.MOTIVATION: 解决SoloPark项目中英文分类目录不符合规范的问题，确保目录结构符合根目录英文、分类目录中文的规范
.CAPABILITIES: 批量重命名目录，支持预览模式，确保转换过程中不丢失文件
.PROBLEM SOLVED: 自动化处理目录重命名，避免手动操作的繁琐和错误
.OUT OF SCOPE: 不处理文件内容的修改，仅处理目录名称的转换
.TRIGGER TIMING: 当需要将现有英文分类目录转换为中文目录时使用
.PARAMETER TargetPath
目标路径，默认为当前父目录中的SoloParkAssets文件夹
.PARAMETER Preview
预览模式，如果为true则仅显示将要执行的操作而不实际执行
.EXAMPLE
PS> .\rename-directories.ps1 -TargetPath "C:\Projects\SoloParkAssets" -Preview $true
#>

param(
    [Parameter(Mandatory=$false)]
    [string]$TargetPath = "",
    
    [Parameter(Mandatory=$false)]
    [bool]$Preview = $true
)

# 定义目录映射关系
$directoryMap = @{
    "PRD_Documents" = "产品需求文档"
    "Architecture_Design" = "架构设计文档"
    "Process_Design" = "流程设计文档"
    "Class_Design" = "类设计文档"
    "Development_Standards" = "开发规范"
    "Testing_Documents" = "测试文档"
    "Project_Management" = "项目管理"
    "Other_Resources" = "其他资料"
    "Strategy" = "战略规划"
    "Market_Research" = "市场调研"
    "User_Stories" = "用户故事"
    "System_Architecture" = "系统架构"
    "Technology_Selection" = "技术选型"
    "Deployment_Architecture" = "部署架构"
    "Business_Processes" = "业务流程"
    "Workflows" = "工作流"
    "Operation_Manuals" = "操作手册"
    "UML_Diagrams" = "UML图"
    "Interface_Definitions" = "接口定义"
    "Data_Models" = "数据模型"
    "Coding_Standards" = "编码规范"
    "Testing_Standards" = "测试规范"
    "Deployment_Standards" = "部署规范"
    "Test_Plans" = "测试计划"
    "Test_Cases" = "测试用例"
    "Test_Reports" = "测试报告"
    "Milestones" = "里程碑"
    "Meeting_Minutes" = "会议纪要"
    "Risk_Assessments" = "风险评估"
    "References" = "参考文献"
    "Training_Materials" = "培训材料"
    "Regulations" = "相关法规"
    "Project_Definitions" = "项目定义"
    "Architecture_Principles" = "架构设计原理"
    "Process_Principles" = "流程设计原理"
    "Class_Principles" = "类设计原理"
    "Miscellaneous" = "其他杂项"
}

# 如果没有指定目标路径，则尝试自动查找
if ($TargetPath -eq "") {
    $ParentDir = Split-Path -Parent $PWD
    $PossiblePaths = @("$ParentDir\SoloParkAssets", "$ParentDir\soloparkassets", "$PWD")
    
    foreach ($path in $PossiblePaths) {
        if (Test-Path $path -PathType Container) {
            $TargetPath = $path
            Write-Host "使用自动找到的路径: $TargetPath"
            break
        }
    }
    
    if ($TargetPath -eq "") {
        Write-Error "未找到目标路径，请手动指定 -TargetPath 参数"
        exit 1
    }
}

# 检查目标路径是否存在
if (-not (Test-Path $TargetPath)) {
    Write-Error "目标路径 '$TargetPath' 不存在"
    exit 1
}

Write-Host "开始处理路径: $TargetPath"
Write-Host "预览模式: $Preview"
Write-Host "=" * 60

# 获取目标目录中的所有子目录
$directories = Get-ChildItem -Path $TargetPath -Directory

$renameOperations = @()
$skippedDirectories = @()

foreach ($dir in $directories) {
    $dirName = $dir.Name
    
    if ($directoryMap.ContainsKey($dirName)) {
        $newName = $directoryMap[$dirName]
        $newPath = Join-Path (Split-Path $dir.FullName) $newName
        
        # 检查新名称的目录是否已存在
        if (Test-Path $newPath) {
            Write-Warning "警告: 目录 '$newPath' 已存在，跳过 '$dirName'"
            $skippedDirectories += @{OldName=$dirName; NewName=$newName; Reason="目标已存在"}
        } else {
            $renameOperations += @{OldPath=$dir.FullName; NewPath=$newPath; OldName=$dirName; NewName=$newName}
            
            if ($Preview) {
                Write-Host "预览: 将重命名 '$dirName' -> '$newName'" -ForegroundColor Cyan
            }
        }
    }
}

if ($Preview) {
    if ($renameOperations.Count -gt 0) {
        Write-Host ""
        Write-Host "预览完成: 找到 $($renameOperations.Count) 个需要重命名的目录" -ForegroundColor Green
        
        $confirm = Read-Host "是否执行实际重命名？(y/N)"
        if ($confirm -eq 'y' -or $confirm -eq 'Y') {
            # 重新调用自身，但设置Preview为false
            & $MyInvocation.MyCommand.Path -TargetPath $TargetPath -Preview $false
            return
        }
    } else {
        Write-Host "未找到需要重命名的目录" -ForegroundColor Yellow
    }
} else {
    # 执行实际的重命名操作
    foreach ($operation in $renameOperations) {
        try {
            Write-Host "正在重命名: '$($operation.OldName)' -> '$($operation.NewName)'" -ForegroundColor Yellow
            Rename-Item -Path $operation.OldPath -NewName $operation.NewName -Force
            Write-Host "  ✓ 成功重命名 '$($operation.OldName)' -> '$($operation.NewName)'" -ForegroundColor Green
        } catch {
            Write-Error "重命名 '$($operation.OldName)' 失败: $_"
            $skippedDirectories += @{OldName=$operation.OldName; NewName=$operation.NewName; Reason=$_}
        }
    }
    
    Write-Host ""
    Write-Host "重命名操作完成!" -ForegroundColor Green
    Write-Host "成功重命名: $($renameOperations.Count - $skippedDirectories.Count) 个目录" -ForegroundColor Green
    if ($skippedDirectories.Count -gt 0) {
        Write-Host "跳过的目录: $($skippedDirectories.Count) 个" -ForegroundColor Red
    }
}

Write-Host "=" * 60