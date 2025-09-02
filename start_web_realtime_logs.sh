#!/bin/bash

# TradingAgents-CN Web服务启动脚本 - 实时日志模式
# 将运行时日志实时输出到终端

set -e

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

# 停止现有服务
stop_existing_services() {
    log_info "停止现有Web服务..."
    
    # 停止streamlit进程
    pkill -f streamlit 2>/dev/null || true
    
    # 停止python进程（谨慎操作，只停止项目相关的）
    pkill -f "python.*web/app.py" 2>/dev/null || true
    
    sleep 2
    log_success "现有服务已停止"
}

# 检查端口
check_port() {
    if lsof -Pi :8080 -sTCP:LISTEN -t >/dev/null 2>&1; then
        log_warning "端口8080已被占用，尝试终止占用进程..."
        lsof -ti:8080 | xargs kill -9 2>/dev/null || true
        sleep 2
    fi
}

# 设置环境变量以启用实时日志
setup_realtime_logging() {
    log_info "配置实时日志输出环境..."
    
    # 设置Python无缓冲输出
    export PYTHONUNBUFFERED=1
    
    # 设置Streamlit日志级别
    export STREAMLIT_LOGGER_LEVEL=INFO
    
    # 强制刷新输出
    export PYTHONIOENCODING=utf-8
    
    log_success "实时日志环境配置完成"
}

# 启动Web服务（实时日志模式）
start_web_service_realtime() {
    log_info "启动Web服务（实时日志模式）..."
    log_warning "注意：日志将实时输出到此终端，按Ctrl+C停止服务"
    echo ""
    log_info "服务启动后访问地址: http://localhost:8080"
    echo ""
    echo "==================== 实时日志输出 ===================="
    
    # 直接运行，不使用后台模式，日志实时输出到终端
    python3 -m streamlit run web/app.py --server.port 8080 --server.address 0.0.0.0 --logger.level=info
}

# 信号处理函数
cleanup() {
    echo ""
    log_info "收到停止信号，正在清理..."
    stop_existing_services
    log_success "服务已停止"
    exit 0
}

# 设置信号处理
trap cleanup SIGINT SIGTERM

# 主函数
main() {
    cd "$(dirname "$0")"
    
    log_info "启动TradingAgents-CN Web服务 - 实时日志模式"
    echo ""
    
    stop_existing_services
    check_port
    setup_realtime_logging
    start_web_service_realtime
}

# 执行主函数
main "$@"