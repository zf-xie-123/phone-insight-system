#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手机洞察报告系统 - 启动脚本
"""
import sys
import os
import subprocess
import webbrowser
from pathlib import Path

def print_title():
    print("=" * 40)
    print("    手机洞察报告系统")
    print("    Phone Insight System")
    print("=" * 40)
    print()

def check_python():
    print("[1/3] 检查Python环境...")
    if sys.version_info < (3, 8):
        print("❌ 错误: 需要 Python 3.8 或更高版本")
        print(f"   当前版本: {sys.version}")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    return True

def install_dependencies():
    print("\n[2/3] 检查并安装依赖...")
    backend_dir = Path(__file__).parent / "backend"
    requirements_file = backend_dir / "requirements.txt"

    if not requirements_file.exists():
        print(f"⚠️  找不到依赖文件: {requirements_file}")
        return True

    try:
        # 先检查是否已安装主要依赖
        import fastapi
        import uvicorn
        import sqlalchemy
        print("✅ 依赖已安装")
        return True
    except ImportError:
        print("📦 正在安装依赖...")
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install",
                "-r", str(requirements_file),
                "-i", "https://pypi.tuna.tsinghua.edu.cn/simple"
            ])
            print("✅ 依赖安装完成")
            return True
        except subprocess.CalledProcessError as e:
            print(f"⚠️  依赖安装可能有问题: {e}")
            print("   尝试继续启动...")
            return True

def start_server():
    print("\n[3/3] 启动服务...")
    print()
    print("=" * 40)
    print("    服务启动成功！")
    print("=" * 40)
    print()
    print("访问地址:")
    print("  - 主应用: http://localhost:8000")
    print("  - API文档: http://localhost:8000/docs")
    print()
    print("按 Ctrl+C 停止服务")
    print("=" * 40)
    print()

    # 自动打开浏览器
    try:
        import time
        time.sleep(2)
        webbrowser.open("http://localhost:8000")
    except:
        pass

    # 切换到backend目录并启动
    backend_dir = Path(__file__).parent / "backend"
    os.chdir(str(backend_dir))

    try:
        import uvicorn
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=False
        )
    except KeyboardInterrupt:
        print("\n\n👋 服务已停止")
    except ImportError:
        print("❌ 错误: uvicorn 未安装")
        print("   请运行: pip install uvicorn")
    except Exception as e:
        print(f"\n❌ 启动失败: {e}")

def main():
    print_title()

    if not check_python():
        input("\n按回车键退出...")
        return

    if not install_dependencies():
        input("\n按回车键退出...")
        return

    start_server()

if __name__ == "__main__":
    main()
