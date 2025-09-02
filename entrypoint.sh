#!/bin/bash

# TradingAgents-CN 项目启动脚本
# 用于启动和重启项目服务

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

# 停止所有相关服务
stop_services() {
    log_info "正在停止所有相关服务..."
    
    # 停止streamlit进程
    pkill -f streamlit 2>/dev/null || true
    
    # 停止python进程（谨慎操作，只停止项目相关的）
    pkill -f "python.*web/app.py" 2>/dev/null || true
    pkill -f "python.*main.py" 2>/dev/null || true
    
    # 停止Redis（如果在运行）
    pkill -f redis-server 2>/dev/null || true
    
    # 停止MongoDB（如果在运行）
    pkill -f mongod 2>/dev/null || true
    
    sleep 2
    log_success "服务停止完成"
}

# 检查并安装依赖
install_dependencies() {
    log_info "检查并安装项目依赖..."
    
    # 检查Python版本
    if ! command -v python3 &> /dev/null; then
        log_error "Python3 未安装，请先安装Python3"
        exit 1
    fi
    
    # 安装pip依赖
    if [ -f "requirements.txt" ]; then
        log_info "安装requirements.txt中的依赖..."
        pip3 install -r requirements.txt --break-system-packages || {
            log_warning "使用--break-system-packages安装依赖"
        }
    fi
    
    # 检查关键依赖
    python3 -c "import streamlit" 2>/dev/null || {
        log_info "安装Streamlit..."
        pip3 install streamlit --break-system-packages
    }
    
    python3 -c "import langchain_openai" 2>/dev/null || {
        log_info "安装langchain-openai..."
        pip3 install langchain-openai --break-system-packages
    }
    
    log_success "依赖安装完成"
}

# 启动Web服务
start_web_service() {
    log_info "启动Web服务..."
    
    # 检查端口是否被占用
    if lsof -Pi :8080 -sTCP:LISTEN -t >/dev/null 2>&1; then
        log_warning "端口8080已被占用，尝试终止占用进程..."
        lsof -ti:8080 | xargs kill -9 2>/dev/null || true
        sleep 2
    fi
    
    # 启动Streamlit应用
    log_info "在端口8080启动Streamlit应用..."
    # 实时输出日志到终端，不重定向到文件
    python3 -m streamlit run web/app.py --server.port 8080 --server.address 0.0.0.0 &
    
    # 等待服务启动
    sleep 5
    
    # 检查服务是否启动成功
    if pgrep -f "streamlit.*web/app.py" > /dev/null; then
        log_success "Web服务启动成功！"
        log_info "访问地址: http://localhost:8080"
    else
        log_error "Web服务启动失败，请检查日志文件 streamlit.log"
        exit 1
    fi
}

# 显示服务状态
show_status() {
    log_info "服务状态检查:"
    
    if pgrep -f "streamlit.*web/app.py" > /dev/null; then
        log_success "✓ Streamlit Web服务正在运行"
        echo "  访问地址: http://localhost:8080"
    else
        log_warning "✗ Streamlit Web服务未运行"
    fi
    
    if pgrep -f redis-server > /dev/null; then
        log_success "✓ Redis服务正在运行"
    else
        log_warning "✗ Redis服务未运行"
    fi
    
    if pgrep -f mongod > /dev/null; then
        log_success "✓ MongoDB服务正在运行"
    else
        log_warning "✗ MongoDB服务未运行"
    fi
}

# 主函数
main() {
    cd "$(dirname "$0")"
    
    case "${1:-start}" in
        "start")
            log_info "启动TradingAgents-CN项目..."
            install_dependencies
            start_web_service
            show_status
            ;;
        "restart")
            log_info "重启TradingAgents-CN项目..."
            stop_services
            install_dependencies
            start_web_service
            show_status
            ;;
        "stop")
            log_info "停止TradingAgents-CN项目..."
            stop_services
            ;;
        "status")
            show_status
            ;;
        "help")
            echo "使用方法: $0 {start|restart|stop|status|help}"
            echo "  start   - 启动项目服务"
            echo "  restart - 重启项目服务"
            echo "  stop    - 停止项目服务"
            echo "  status  - 查看服务状态"
            echo "  help    - 显示帮助信息"
            ;;
        *)
            log_error "未知命令: $1"
            echo "使用 '$0 help' 查看帮助信息"
            exit 1
            ;;
    esac
}

# 执行主函数
main "$@"