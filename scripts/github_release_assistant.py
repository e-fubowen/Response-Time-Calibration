#!/usr/bin/env python3
"""
GitHub发布助手

这个脚本帮助完成GitHub发布的最后步骤：
1. 创建GitHub仓库
2. 推送代码到GitHub
3. 创建第一个Release
4. 配置GitHub Secrets

使用方法:
    python scripts/github_release_assistant.py
"""

import os
import sys
import subprocess
import webbrowser
from pathlib import Path

def print_step(step_number, step_title):
    """打印步骤信息"""
    print(f"\n{'='*60}")
    print(f"步骤 {step_number}: {step_title}")
    print(f"{'='*60}")

def check_git_config():
    """检查git配置"""
    print_step(1, "检查Git配置")
    
    try:
        # 检查用户名和邮箱
        username = subprocess.run(['git', 'config', 'user.name'], capture_output=True, text=True).strip()
        email = subprocess.run(['git', 'config', 'user.email'], capture_output=True, text=True).strip()
        
        if not username or not email:
            print("❌ Git用户信息未配置")
            print("\n请运行以下命令配置Git:")
            print("git config --global user.name 'Your Name'")
            print("git config --global user.email 'your.email@example.com'")
            return False
        
        print(f"✓ Git用户名: {username}")
        print(f"✓ Git邮箱: {email}")
        return True
        
    except Exception as e:
        print(f"❌ 检查Git配置失败: {e}")
        return False

def check_github_cli():
    """检查GitHub CLI是否安装"""
    print_step(2, "检查GitHub CLI")
    
    try:
        result = subprocess.run(['gh', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✓ GitHub CLI已安装: {result.stdout.strip()}")
            return True
        else:
            print("❌ GitHub CLI未安装")
            print("\n请安装GitHub CLI:")
            print("  Windows: https://github.com/cli/cli/releases")
            print("  macOS: brew install gh")
            print("  Linux: sudo apt-get install gh")
            return False
            
    except FileNotFoundError:
        print("❌ GitHub CLI未安装")
        print("\n请安装GitHub CLI:")
        print("  Windows: https://github.com/cli/cli/releases")
        print("  macOS: brew install gh")
        print("  Linux: sudo apt-get install gh")
        return False

def authenticate_github():
    """GitHub身份验证"""
    print_step(3, "GitHub身份验证")
    
    try:
        result = subprocess.run(['gh', 'auth', 'status'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ GitHub身份验证已通过")
            return True
        else:
            print("❌ GitHub身份验证失败")
            print("\n请运行以下命令进行身份验证:")
            print("gh auth login")
            print("或")
            print("gh auth login --web")
            return False
            
    except Exception as e:
        print(f"❌ GitHub身份验证检查失败: {e}")
        return False

def create_github_repository(repo_name="Response-Time-Calibration"):
    """创建GitHub仓库"""
    print_step(4, "创建GitHub仓库")
    
    print(f"准备创建GitHub仓库: {repo_name}")
    print("请选择创建仓库的方式:")
    print("1. 使用GitHub CLI自动创建 (推荐)")
    print("2. 手动创建 (网页)")
    
    choice = input("请输入选择 (1/2): ").strip()
    
    if choice == "1":
        try:
            # 使用GitHub CLI创建仓库
            result = subprocess.run([
                'gh', 'repo', 'create', repo_name,
                '--public',  # 创建公开仓库
                '--source=.',
                '--remote=origin',
                '--push'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"✓ GitHub仓库创建成功: {repo_name}")
                return True
            else:
                print(f"❌ 仓库创建失败: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ 使用GitHub CLI创建仓库失败: {e}")
            return False
    
    elif choice == "2":
        # 打开GitHub网页手动创建
        print("即将打开GitHub网页创建仓库...")
        print("请在网页上完成以下步骤:")
        print(f"1. 仓库名称: {repo_name}")
        print("2. 设置为Public (私有仓库需要付费)")
        print("3. 不要添加README、.gitignore、license (已包含)")
        print("4. 点击'Create repository'")
        print("5. 创建完成后返回这里继续")
        
        input("按回车键打开GitHub网页...")
        
        try:
            # 尝试打开GitHub创建页面
            webbrowser.open(f"https://github.com/new")
            print("✓ 已打开GitHub网页")
            print("请在网页创建仓库后，按回车键继续...")
            input()
            return True
        except:
            print("无法自动打开浏览器，请手动访问:")
            print(f"https://github.com/new")
            input("创建完成后按回车键继续...")
            return True
    
    else:
        print("❌ 无效选择")
        return False

def setup_git_remote(repo_name="Response-Time-Calibration"):
    """设置Git远程仓库"""
    print_step(5, "设置Git远程仓库")
    
    try:
        # 检查是否已有远程仓库
        result = subprocess.run(['git', 'remote', '-v'], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✓ 已有远程仓库配置:")
            print(result.stdout)
            return True
        
        # 添加远程仓库
        remote_url = f"https://github.com/{repo_name}.git"
        result = subprocess.run(['git', 'remote', 'add', 'origin', remote_url], capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✓ 远程仓库设置成功: {remote_url}")
            return True
        else:
            print(f"❌ 远程仓库设置失败: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ 设置远程仓库失败: {e}")
        return False

def push_to_github():
    """推送到GitHub"""
    print_step(6, "推送到GitHub")
    
    try:
        # 推送代码
        result = subprocess.run(['git', 'push', '-u', 'origin', 'main'], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✓ 代码推送成功")
            return True
        else:
            print(f"❌ 代码推送失败: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ 推送代码失败: {e}")
        return False

def create_github_release():
    """创建GitHub Release"""
    print_step(7, "创建GitHub Release")
    
    try:
        # 获取当前版本号
        result = subprocess.run(['git', 'describe', '--tags'], capture_output=True, text=True)
        if result.returncode == 0:
            version = result.stdout.strip()
            print(f"当前版本: {version}")
        else:
            version = "1.0.0"
            print(f"使用默认版本: {version}")
        
        # 创建Release
        result = subprocess.run([
            'gh', 'release', 'create', version,
            '--title', f'Release {version}',
            '--notes-file', 'RELEASE_NOTES.md'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✓ GitHub Release创建成功: {version}")
            return True
        else:
            print(f"❌ 创建GitHub Release失败: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ 创建GitHub Release失败: {e}")
        return False

def configure_github_secrets():
    """配置GitHub Secrets"""
    print_step(8, "配置GitHub Secrets")
    
    print("GitHub Secrets配置说明:")
    print("为了使用完整的功能，需要在GitHub仓库中配置以下Secrets:")
    print("")
    print("1. PYPI_API_TOKEN - PyPI发布API令牌")
    print("   - 获取地址: https://pypi.org/manage/account/token/")
    print("   - 用途: 自动发布到PyPI")
    print("")
    print("2. SLACK_WEBHOOK - Slack通知Webhook")
    print("   - 获取地址: Slack设置")
    print("   - 用途: 部署通知")
    print("")
    print("3. DOCKER_USERNAME/DOCKER_PASSWORD - Docker Hub凭据")
    print("   - 获取地址: Docker Hub账户设置")
    print("   - 用途: Docker镜像发布")
    print("")
    
    choice = input("是否现在配置GitHub Secrets? (y/N): ").strip().lower()
    
    if choice == 'y':
        try:
            # 打开仓库设置页面
            repo_name = "Response-Time-Calibration"
            webbrowser.open(f"https://github.com/{repo_name}/settings/secrets/actions")
            print("✓ 已打开GitHub Secrets设置页面")
            print("请在网页上添加上述Secrets")
            return True
        except:
            print("无法自动打开浏览器，请手动访问:")
            print(f"https://github.com/{repo_name}/settings/secrets/actions")
            return True
    else:
        print("跳过GitHub Secrets配置")
        return True

def verify_deployment():
    """验证部署"""
    print_step(9, "验证部署")
    
    print("请检查以下项目:")
    print("✓ GitHub仓库是否创建成功")
    print("✓ 代码是否推送成功")
    print("✓ CI/CD流水线是否正常运行")
    print("✓ 文档是否正确显示")
    
    try:
        # 检查GitHub Actions状态
        result = subprocess.run(['gh', 'run', 'list', '--limit', '1'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ GitHub Actions正在运行")
        else:
            print("⚠️  GitHub Actions可能未启动")
    except:
        print("⚠️  无法检查GitHub Actions状态")
    
    input("按回车键继续...")
    return True

def main():
    """主函数"""
    print("=" * 60)
    print("Response Time Calibration - GitHub发布助手")
    print("=" * 60)
    
    # 检查当前目录
    current_dir = Path.cwd()
    project_root = current_dir / "Response Time Calibration"
    
    if not project_root.exists():
        print("❌ 未找到项目目录")
        print(f"请确保在项目根目录运行: {project_root}")
        return False
    
    os.chdir(project_root)
    print(f"当前项目目录: {project_root}")
    
    # 执行发布步骤
    steps = [
        check_git_config,
        check_github_cli,
        authenticate_github,
        create_github_repository,
        setup_git_remote,
        push_to_github,
        create_github_release,
        configure_github_secrets,
        verify_deployment
    ]
    
    for step_func in steps:
        if not step_func():
            print(f"❌ 步骤失败: {step_func.__name__}")
            return False
    
    print("\n" + "=" * 60)
    print("🎉 GitHub发布完成!")
    print("=" * 60)
    print("")
    print("接下来可以做的事情:")
    print("1. 访问GitHub仓库查看代码")
    print("2. 查看CI/CD流水线状态")
    print("3. 阅读项目文档")
    print("4. 安装并测试项目")
    print("5. 分享给其他人使用")
    print("")
    print("项目链接: https://github.com/Response-Time-Calibration")
    print("文档链接: https://github.com/Response-Time-Calibration/blob/main/README.md")
    print("")
    print("感谢使用Response Time Calibration!")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)