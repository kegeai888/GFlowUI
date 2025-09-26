#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GFlowUI - ComfyUI图像生成前端界面
基于Gradio的Web界面，调用ComfyUI API进行图像生成
"""

import os
import sys
import argparse
import requests
import time

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

from frontend import common as ui


def check_comfyui_connection(url, timeout=10):
    """
    检查ComfyUI后端连接 - 改进的检测机制
    """
    print(f"🔍 正在检测ComfyUI后端连接: {url}")

    # 检查多个API端点
    endpoints = ['/system_stats', '/queue', '/system']

    for endpoint in endpoints:
        try:
            print(f"   尝试连接端点: {endpoint}")
            response = requests.get(f"{url}{endpoint}", timeout=timeout//len(endpoints))
            if response.status_code == 200:
                print(f"✅ ComfyUI后端连接成功! (通过 {endpoint})")
                return True
        except requests.exceptions.RequestException:
            continue

    print(f"⚠️  ComfyUI后端暂时无法连接，但将继续启动前端")
    print("💡 提示：")
    print("   1. ComfyUI可能仍在启动中，请等待30-60秒")
    print("   2. 如果ComfyUI未启动，请检查 /tmp/comfyui.log 日志")
    print("   3. 可以手动运行: cd /root/ComfyUI && python main.py --listen 0.0.0.0 --port 8188")
    return True  # 总是返回True，允许前端启动


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="GFlowUI - ComfyUI图像生成前端")
    parser.add_argument('--port', type=int, default=7860, help='前端Web界面端口 (默认: 7860)')
    parser.add_argument('--backend-url', type=str, default="http://127.0.0.1:8188",
                       help='ComfyUI后端URL (默认: http://127.0.0.1:8188)')
    parser.add_argument('--share', action='store_true', help='创建公共分享链接')
    parser.add_argument('--debug', action='store_true', help='启用调试模式')
    parser.add_argument('--wait-comfyui', action='store_true', help='等待ComfyUI启动后再启动前端')

    args = parser.parse_args()

    print("=" * 50)
    print("    GFlowUI - ComfyUI图像生成前端")
    print("=" * 50)
    print(f"📦 前端端口: {args.port}")
    print(f"🔗 后端地址: {args.backend_url}")
    print(f"🌍 公共分享: {'开启' if args.share else '关闭'}")
    print(f"🐛 调试模式: {'开启' if args.debug else '关闭'}")
    print("=" * 50)

    # 检查ComfyUI后端连接
    check_comfyui_connection(args.backend_url)

    # 创建输出目录
    output_dir = os.path.join(current_dir, "outputs")
    os.makedirs(output_dir, exist_ok=True)

    # 启动Gradio界面
    try:
        print(f"\n🚀 正在启动GFlowUI前端界面...")
        demo = ui.gradio_ui(args.backend_url, "/root/ComfyUI")  # 使用ComfyUI路径

        demo.launch(
            server_name="0.0.0.0",
            server_port=args.port,
            share=args.share,
            debug=args.debug,
            show_error=True,
            quiet=False
        )
    except KeyboardInterrupt:
        print(f"\n🛑 用户中断，正在退出...")
    except Exception as e:
        print(f"\n❌ 启动失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()