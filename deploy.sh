#!/bin/bash

# XMind到Excel转换器 - 一键部署脚本
# 适用于 Ubuntu/CentOS 服务器

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

# 检查系统
check_system() {
    if command -v apt-get >/dev/null 2>&1; then
        SYSTEM="ubuntu"
        PACKAGE_MANAGER="apt-get"
    elif command -v yum >/dev/null 2>&1; then
        SYSTEM="centos"
        PACKAGE_MANAGER="yum"
    else
        log_error "不支持的Linux发行版"
        exit 1
    fi
    log_info "检测到系统: $SYSTEM"
}

# 安装系统依赖
install_system_deps() {
    log_step "1. 安装系统依赖包..."
    
    if [ "$SYSTEM" = "ubuntu" ]; then
        $PACKAGE_MANAGER update -y
        $PACKAGE_MANAGER install -y python3 python3-pip python3-venv nginx git curl wget
        
        # 安装Supervisor（Ubuntu）
        $PACKAGE_MANAGER install -y supervisor
        
    else
        # CentOS系统
        
        # 首先安装EPEL仓库（CentOS 7需要）
        if ! rpm -q epel-release >/dev/null 2>&1; then
            log_info "安装EPEL仓库..."
            $PACKAGE_MANAGER install -y epel-release
        fi
        
        # 更新软件包缓存
        $PACKAGE_MANAGER makecache
        
        # 安装基础依赖
        $PACKAGE_MANAGER install -y python3 python3-pip git curl wget
        
        # 安装Nginx（从EPEL仓库）
        if $PACKAGE_MANAGER list available nginx | grep -q nginx; then
            $PACKAGE_MANAGER install -y nginx
        else
            log_warn "Nginx在仓库中不可用，将直接使用Gunicorn"
        fi
        
        # 安装Supervisor（从EPEL仓库）
        if $PACKAGE_MANAGER list available supervisor | grep -q supervisor; then
            $PACKAGE_MANAGER install -y supervisor
        else
            log_warn "Supervisor在仓库中不可用，将使用pip安装"
        fi
    fi
    
    log_info "系统依赖安装完成"
    
    # 验证Supervisor安装，如果包管理器安装失败则使用pip
    if ! command -v supervisorctl >/dev/null 2>&1; then
        log_info "使用pip安装Supervisor..."
        
        # 使用pip安装Supervisor
        pip3 install supervisor
        
        if ! command -v supervisorctl >/dev/null 2>&1; then
            log_error "Supervisor安装失败，请检查网络连接或手动安装"
            log_info "可以尝试手动安装: pip3 install supervisor"
            exit 1
        else
            log_info "Supervisor通过pip安装成功"
        fi
    else
        log_info "Supervisor安装验证成功"
    fi
}

# 创建应用目录
create_app_dir() {
    log_step "2. 创建应用目录结构..."
    
    mkdir -p /opt/xmind-to-excel
    mkdir -p /opt/xmind-to-excel/{uploads,uploadfile,logs,static}
    
    log_info "应用目录创建完成"
}

# 复制应用文件
copy_app_files() {
    log_step "3. 复制应用文件..."
    
    # 获取当前脚本所在目录
    SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
    
    # 复制所有必要文件，包括src目录结构
    cp -r "$SCRIPT_DIR"/* /opt/xmind-to-excel/ 2>/dev/null || true
    
    # 删除不需要的文件
    cd /opt/xmind-to-excel
    rm -f deploy.sh 2>/dev/null || true
    
    log_info "应用文件复制完成"
}

# 设置Python环境
setup_python_env() {
    log_step "4. 设置Python虚拟环境..."
    
    cd /opt/xmind-to-excel
    
    # 创建虚拟环境
    python3 -m venv venv
    
    # 激活虚拟环境并安装依赖
    source venv/bin/activate
    pip install --upgrade pip
    pip install Flask>=2.0.0 Werkzeug>=2.0.0 openpyxl>=3.0.0 xmltodict>=0.13.0 xmindparser>=1.0.0 gunicorn
    
    # 验证gunicorn安装
    if [ -f "venv/bin/gunicorn" ]; then
        log_info "gunicorn安装成功"
    else
        log_error "gunicorn安装失败，尝试重新安装..."
        pip install gunicorn --force-reinstall
        
        if [ -f "venv/bin/gunicorn" ]; then
            log_info "gunicorn重新安装成功"
        else
            log_error "gunicorn安装仍然失败，请检查网络连接"
            exit 1
        fi
    fi
    
    log_info "Python环境设置完成"
}

# 创建Gunicorn配置
create_gunicorn_config() {
    log_step "5. 创建Gunicorn配置..."
    
    cat > /opt/xmind-to-excel/gunicorn_config.py << 'EOF'
# Gunicorn配置文件
bind = "0.0.0.0:8000"
workers = 2
worker_class = "sync"
worker_connections = 1000
timeout = 30
max_requests = 1000
max_requests_jitter = 100
preload_app = True

# 日志配置
accesslog = "/opt/xmind-to-excel/logs/gunicorn_access.log"
errorlog = "/opt/xmind-to-excel/logs/gunicorn_error.log"
loglevel = "info"

# 进程名称
proc_name = "xmind_to_excel"
EOF
    
    log_info "Gunicorn配置创建完成"
}

# 创建Supervisor配置
create_supervisor_config() {
    log_step "6. 创建Supervisor配置..."
    
    if [ "$SYSTEM" = "ubuntu" ]; then
        USER="www-data"
        CONFIG_DIR="/etc/supervisor/conf.d"
        SERVICE_NAME="supervisor"
    else
        USER="nginx"
        CONFIG_DIR="/etc/supervisord.d"
        SERVICE_NAME="supervisord"
    fi
    
    # 确保配置目录存在
    mkdir -p $CONFIG_DIR
    
    # 检查gunicorn命令路径
    if [ -f "/opt/xmind-to-excel/venv/bin/gunicorn" ]; then
        GUNICORN_CMD="/opt/xmind-to-excel/venv/bin/gunicorn"
    elif command -v gunicorn >/dev/null 2>&1; then
        GUNICORN_CMD="gunicorn"
    else
        log_error "未找到gunicorn命令，请检查Python虚拟环境"
        exit 1
    fi
    
    # 检查Supervisor主配置文件
    if [ ! -f "/etc/supervisor/supervisord.conf" ] && [ ! -f "/etc/supervisord.conf" ]; then
        log_warn "Supervisor主配置文件不存在，创建基本配置..."
        
        if [ "$SYSTEM" = "ubuntu" ]; then
            mkdir -p /etc/supervisor
            cat > /etc/supervisor/supervisord.conf << 'SUPERVISOR_EOF'
[unix_http_server]
file=/var/run/supervisor.sock
chmod=0700

[supervisord]
logfile=/var/log/supervisor/supervisord.log
pidfile=/var/run/supervisord.pid
childlogdir=/var/log/supervisor

[rpcinterface:supervisor]
supervisor.rpcinterface_factory = supervisor.rpcinterface:make_main_rpcinterface

[supervisorctl]
serverurl=unix:///var/run/supervisor.sock

[include]
files = /etc/supervisor/conf.d/*.conf
SUPERVISOR_EOF
        else
            cat > /etc/supervisord.conf << 'SUPERVISOR_EOF'
[unix_http_server]
file=/var/run/supervisor.sock
chmod=0700

[supervisord]
logfile=/var/log/supervisor/supervisord.log
pidfile=/var/run/supervisord.pid
childlogdir=/var/log/supervisor

[rpcinterface:supervisor]
supervisor.rpcinterface_factory = supervisor.rpcinterface:make_main_rpcinterface

[supervisorctl]
serverurl=unix:///var/run/supervisor.sock

[include]
files = /etc/supervisord.d/*.conf
SUPERVISOR_EOF
        fi
    fi
    
    cat > $CONFIG_DIR/xmind-to-excel.conf << EOF
[program:xmind-to-excel]
command=$GUNICORN_CMD -c /opt/xmind-to-excel/gunicorn_config.py run:app
directory=/opt/xmind-to-excel
user=$USER
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/opt/xmind-to-excel/logs/supervisor.log
stderr_logfile=/opt/xmind-to-excel/logs/supervisor_error.log
environment=PYTHONPATH="/opt/xmind-to-excel"
EOF
    
    log_info "Supervisor配置创建完成"
}

# 创建Nginx配置（可选）
create_nginx_config() {
    log_step "7. 配置Web服务..."
    
    # 检查是否安装了Nginx
    if command -v nginx >/dev/null 2>&1; then
        log_info "检测到Nginx已安装，创建Nginx配置..."
        
        if [ "$SYSTEM" = "ubuntu" ]; then
            CONFIG_DIR="/etc/nginx/sites-available"
            ENABLED_DIR="/etc/nginx/sites-enabled"
            
            mkdir -p $CONFIG_DIR $ENABLED_DIR
            
            cat > $CONFIG_DIR/xmind-to-excel << 'EOF'
server {
    listen 80;
    server_name localhost;
    
    client_max_body_size 100M;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /static {
        alias /opt/xmind-to-excel/static;
        expires 30d;
    }
    
    location /uploads {
        alias /opt/xmind-to-excel/uploads;
        expires 30d;
    }
}
EOF
            
            ln -sf $CONFIG_DIR/xmind-to-excel $ENABLED_DIR/
            rm -f $ENABLED_DIR/default 2>/dev/null || true
            
        else
            # CentOS
            mkdir -p /etc/nginx/conf.d
            cat > /etc/nginx/conf.d/xmind-to-excel.conf << 'EOF'
server {
    listen 80;
    server_name localhost;
    
    client_max_body_size 100M;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /static {
        alias /opt/xmind-to-excel/static;
        expires 30d;
    }
    
    location /uploads {
        alias /opt/xmind-to-excel/uploads;
        expires 30d;
    }
}
EOF
        fi
        
        log_info "Nginx配置创建完成"
    else
        log_warn "未检测到Nginx，将直接使用Gunicorn提供服务（端口8000）"
        
        # 修改Gunicorn配置为监听所有接口
        cat > /opt/xmind-to-excel/gunicorn_config.py << 'EOF'
# Gunicorn配置文件
bind = "0.0.0.0:8000"
workers = 2
worker_class = "sync"
worker_connections = 1000
timeout = 30
max_requests = 1000
max_requests_jitter = 100
preload_app = True

# 日志配置
accesslog = "/opt/xmind-to-excel/logs/gunicorn_access.log"
errorlog = "/opt/xmind-to-excel/logs/gunicorn_error.log"
loglevel = "info"

# 进程名称
proc_name = "xmind_to_excel"
EOF
        
        log_info "Gunicorn配置已更新为监听所有接口"
    fi
}

# 设置权限
set_permissions() {
    log_step "8. 设置文件权限..."
    
    # 检测可用的Web用户
    if id "www-data" &>/dev/null; then
        USER="www-data"
        log_info "使用www-data用户设置权限"
    elif id "nginx" &>/dev/null; then
        USER="nginx"
        log_info "使用nginx用户设置权限"
    elif id "apache" &>/dev/null; then
        USER="apache"
        log_info "使用apache用户设置权限"
    else
        # 如果没有Web用户，使用当前用户
        USER="$(whoami)"
        log_warn "未找到Web用户，使用当前用户$USER设置权限"
    fi
    
    # 设置目录权限
    chmod -R 755 /opt/xmind-to-excel
    
    # 设置上传目录权限（允许Web用户写入）
    chmod -R 777 /opt/xmind-to-excel/uploads
    chmod -R 777 /opt/xmind-to-excel/uploadfile
    
    # 如果找到Web用户，设置文件所有者
    if [ "$USER" != "$(whoami)" ]; then
        chown -R $USER:$USER /opt/xmind-to-excel
        log_info "文件所有者已设置为$USER"
    fi
    
    log_info "文件权限设置完成"
}

# 启动服务
start_services() {
    log_step "9. 启动服务..."
    
    # 检测Supervisor服务名称
    if systemctl list-unit-files | grep -q "supervisor.service"; then
        SERVICE_NAME="supervisor"
    elif systemctl list-unit-files | grep -q "supervisord.service"; then
        SERVICE_NAME="supervisord"
    else
        log_error "未找到Supervisor服务，请手动安装Supervisor"
        exit 1
    fi
    
    log_info "检测到Supervisor服务: $SERVICE_NAME"
    
    # 启动Supervisor服务
    systemctl start $SERVICE_NAME
    systemctl enable $SERVICE_NAME
    
    # 等待Supervisor启动
    sleep 5
    
    # 检查Supervisor状态
    if ! systemctl is-active --quiet $SERVICE_NAME; then
        log_error "Supervisor服务启动失败，尝试重新启动..."
        systemctl restart $SERVICE_NAME
        sleep 3
        
        if ! systemctl is-active --quiet $SERVICE_NAME; then
            log_error "Supervisor服务仍然无法启动，请检查日志"
            journalctl -u $SERVICE_NAME --no-pager -l
            exit 1
        fi
    fi
    
    log_info "Supervisor服务启动成功"
    
    # 启动应用
    supervisorctl reread
    supervisorctl update
    supervisorctl start xmind-to-excel
    
    # 检查应用启动状态
    sleep 3
    if supervisorctl status xmind-to-excel | grep -q "RUNNING"; then
        log_info "✅ 应用启动成功"
    else
        log_error "❌ 应用启动失败"
        supervisorctl status xmind-to-excel
    fi
    
    # 检查并启动Nginx（如果已安装）
    if command -v nginx >/dev/null 2>&1; then
        # 测试Nginx配置
        nginx -t
        
        # 重启Nginx
        systemctl restart nginx
        systemctl enable nginx
        log_info "Nginx服务已启动"
    else
        log_info "未安装Nginx，应用将通过Gunicorn直接提供服务（端口# 应该绑定到0.0.0.0而不是127.0.0.1
bind = "0.0.0.0:8000"）"
    fi
    
    log_info "服务启动完成"
}

# 配置防火墙
setup_firewall() {
    log_step "10. 配置防火墙..."
    
    # 检查防火墙是否运行
    if systemctl is-active firewalld >/dev/null 2>&1; then
        # 开放HTTP端口
        firewall-cmd --permanent --add-service=http
        firewall-cmd --reload
        log_info "防火墙已配置，HTTP端口已开放"
    elif systemctl is-active ufw >/dev/null 2>&1; then
        # Ubuntu系统使用ufw
        ufw allow http
        log_info "防火墙已配置，HTTP端口已开放"
    else
        log_warn "防火墙未运行，跳过防火墙配置"
        log_info "如果需要外部访问，请手动配置防火墙或使用云服务商的安全组规则"
    fi
}

# 验证部署
verify_deployment() {
    log_step "11. 验证部署..."
    
    sleep 5
    
    # 检查服务状态
    echo ""
    log_info "检查服务状态:"
    supervisorctl status xmind-to-excel
    
    if command -v nginx >/dev/null 2>&1; then
        systemctl status nginx --no-pager -l
    fi
    
    # 测试应用
    echo ""
    log_info "测试应用访问:"
    if curl -s http://localhost:8000 >/dev/null; then
        log_info "✅ 应用内部访问正常"
    else
        log_error "❌ 应用内部访问失败"
    fi
    
    echo ""
    log_info "部署完成！"
    
    if command -v nginx >/dev/null 2>&1; then
        log_info "应用访问地址: http://$(curl -s ifconfig.me)"
        log_info "或使用服务器IP: http://您的服务器IP"
    else
        log_info "应用访问地址: http://$(curl -s ifconfig.me):8000"
        log_info "或使用服务器IP: http://您的服务器IP:8000"
        log_info "注意：应用直接运行在8000端口，请确保防火墙已开放该端口"
    fi
    
    echo ""
}

# 显示管理命令
show_management_commands() {
    log_step "12. 部署完成！管理命令如下:"
    
    cat << 'EOF'

📋 常用管理命令:

# 查看应用状态
sudo supervisorctl status xmind-to-excel

# 重启应用
sudo supervisorctl restart xmind-to-excel

# 停止应用
sudo supervisorctl stop xmind-to-excel

# 查看应用日志
sudo tail -f /opt/xmind-to-excel/logs/gunicorn_error.log

# 重启Nginx
sudo systemctl restart nginx

# 查看Nginx状态
sudo systemctl status nginx

# 查看所有日志
sudo tail -f /opt/xmind-to-excel/logs/*.log

📁 重要目录:
- 应用目录: /opt/xmind-to-excel/
- 日志目录: /opt/xmind-to-excel/logs/
- 上传文件: /opt/xmind-to-excel/uploads/

EOF
}

# 主部署函数
main() {
    echo ""
    log_info "🚀 开始部署XMind到Excel转换应用..."
    echo ""
    
    # 检查是否为root用户
    if [ "$EUID" -ne 0 ]; then
        log_error "请使用root用户运行此脚本: sudo ./deploy.sh"
        exit 1
    fi
    
    # 执行部署步骤
    check_system
    install_system_deps
    create_app_dir
    copy_app_files
    setup_python_env
    create_gunicorn_config
    create_supervisor_config
    create_nginx_config
    set_permissions
    start_services
    setup_firewall
    verify_deployment
    show_management_commands
    
    echo ""
    log_info "🎉 部署完成！"
    log_info "🌐 访问地址: http://您的服务器IP"
    echo ""
}

# 执行主函数
main "$@"