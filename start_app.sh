#!/bin/bash

# GFlowUI 启动脚本
# 功能：检测端口占用、管理进程、启动ComfyUI后端和前端服务

set -e  # 遇到错误立即退出

echo "========================================="
echo "         GFlowUI 启动脚本"
echo "========================================="

# 配置参数
FRONTEND_PORT=7860
BACKEND_PORT=8188
CONDA_ENV="py312"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMFYUI_DIR="/root/ComfyUI"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检测端口占用并杀死进程
kill_port_process() {
    local port=$1
    local process_name=$2

    log_info "检测端口 $port 占用情况..."

    # 查找占用指定端口的进程
    local pids=$(python3 -c "
import socket
import psutil
import sys

def find_processes_using_port(port):
    pids = []
    for proc in psutil.process_iter(['pid', 'name', 'connections']):
        try:
            for conn in proc.info['connections']:
                if conn.laddr.port == $port:
                    pids.append(proc.info['pid'])
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess, AttributeError):
            pass
    return pids

pids = find_processes_using_port($port)
if pids:
    print(' '.join(map(str, pids)))
" 2>/dev/null || echo "")

    if [ -n "$pids" ]; then
        log_warning "发现端口 $port 被以下进程占用: $pids"
        for pid in $pids; do
            log_info "正在杀死进程 $pid ($process_name)..."
            if kill -9 "$pid" 2>/dev/null; then
                log_success "成功杀死进程 $pid"
            else
                log_error "无法杀死进程 $pid (可能已经不存在)"
            fi
        done
        sleep 2  # 等待进程完全终止
    else
        log_success "端口 $port 未被占用"
    fi
}

# 检测ComfyUI后端是否运行
check_comfyui_backend() {
    log_info "检测ComfyUI后端服务状态..."

    # 检查进程是否存在
    local comfyui_process=$(python3 -c "
import psutil
import sys
for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
    try:
        if proc.info['name'] == 'python' and proc.info['cmdline']:
            cmdline = ' '.join(proc.info['cmdline'])
            if 'main.py' in cmdline and ('--port' in cmdline or '8188' in cmdline or 'ComfyUI' in cmdline):
                print(proc.info['pid'])
                sys.exit(0)
    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
        pass
sys.exit(1)
" 2>/dev/null || echo "")

    if [ -n "$comfyui_process" ]; then
        log_success "发现ComfyUI进程 (PID: $comfyui_process)，直接启动前端"
        return 0
    fi

    log_warning "ComfyUI后端服务未运行，需要启动"
    return 1
}

# 启动ComfyUI后端
start_comfyui_backend() {
    log_info "启动ComfyUI后端服务..."

    if [ ! -d "$COMFYUI_DIR" ]; then
        log_error "ComfyUI目录不存在: $COMFYUI_DIR"
        exit 1
    fi

    # 后台启动ComfyUI
    cd "$COMFYUI_DIR"
    log_info "正在启动ComfyUI，请稍候..."
    nohup bash -l -c "source /usr/local/miniconda3/etc/profile.d/conda.sh; conda activate $CONDA_ENV; python main.py --listen 0.0.0.0 --port $BACKEND_PORT" > /tmp/comfyui.log 2>&1 &

    local comfyui_pid=$!
    log_info "ComfyUI后端启动中，PID: $comfyui_pid"

    # 等待服务启动 - 改进的检测机制
    local max_wait=120  # 增加等待时间到120秒
    local count=0

    log_info "等待ComfyUI服务完全启动..."
    log_info "检测机制：进程检查 + 端口检查 + API检查"

    # 先检查端口是否开始监听（通常比API快）
    while [ $count -lt $max_wait ]; do
        # 检查进程是否还存在
        if ! kill -0 "$comfyui_pid" 2>/dev/null; then
            log_error "ComfyUI进程异常退出，请检查日志: /tmp/comfyui.log"
            echo "--- 最近日志内容 ---"
            tail -20 /tmp/comfyui.log
            exit 1
        fi

        # 检查端口是否监听（通常比API响应快）
        if netstat -tlnp 2>/dev/null | grep -q ":$BACKEND_PORT "; then
            log_info "端口 $BACKEND_PORT 已开始监听，等待API服务就绪..."

            # 等待API服务就绪
            local api_wait=30
            local api_count=0
            while [ $api_count -lt $api_wait ]; do
                # 检查多个API端点
                if python3 -c "
import requests
import sys
try:
    # 尝试多个端点
    endpoints = ['/system_stats', '/queue', '/system']
    for endpoint in endpoints:
        try:
            response = requests.get(f'http://localhost:$BACKEND_PORT{endpoint}', timeout=3)
            if response.status_code == 200:
                sys.exit(0)
        except:
            continue
    sys.exit(1)
except:
    sys.exit(1)
" 2>/dev/null; then
                    log_success "ComfyUI后端服务启动成功！(PID: $comfyui_pid)"
                    return 0
                fi

                if [ $((api_count % 5)) -eq 0 ]; then
                    echo -n "."
                fi
                sleep 1
                api_count=$((api_count + 1))
            done

            log_info "API服务未在预期时间内响应，但服务可能已启动，继续..."
            return 0
        fi

        # 显示启动进度
        if [ $((count % 10)) -eq 0 ]; then
            echo -n "."
        fi

        sleep 1
        count=$((count + 1))
    done

    echo ""
    log_error "ComfyUI后端启动超时，请检查日志: /tmp/comfyui.log"
    echo "--- 最近日志内容 ---"
    tail -30 /tmp/comfyui.log
    exit 1
}

# 启动前端服务
start_frontend() {
    log_info "启动GFlowUI前端服务..."

    cd "$SCRIPT_DIR"

    # 激活虚拟环境并启动前端
    bash -l -c "source /usr/local/miniconda3/etc/profile.d/conda.sh; conda activate $CONDA_ENV; python app.py --port $FRONTEND_PORT --backend-url http://127.0.0.1:$BACKEND_PORT"
}

# 主函数
main() {
    log_info "开始启动GFlowUI..."

    # 1. 检测并清理前端端口
    kill_port_process $FRONTEND_PORT "GFlowUI前端"

    # 2. 检测ComfyUI后端状态
    if ! check_comfyui_backend; then
        start_comfyui_backend
    fi

    # 3. 启动前端服务
    log_info "所有检查完成，正在启动前端服务..."
    echo "========================================="
    start_frontend
}

# 捕获Ctrl+C信号，优雅退出
trap 'log_info "接收到退出信号，正在清理..."; exit 0' INT TERM

# 执行主函数
main "$@"