#!/usr/bin/env python3
"""
XMind转Excel Web应用
支持用户上传XMind文件并下载转换后的Excel文件
"""

import os
import uuid
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, send_file, flash
from werkzeug.utils import secure_filename
from xmind_parser import XMindParser
from excel_converter import ExcelConverter

# 创建Flask应用
app = Flask(__name__)
app.secret_key = 'xmind-to-excel-secret-key'

# 配置上传设置
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'xmind'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# 创建上传目录
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """主页 - 文件上传页面"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """处理文件上传并直接下载转换后的Excel文件"""
    # 检查是否有文件被上传
    if 'file' not in request.files:
        flash('请选择要上传的文件', 'error')
        return redirect(request.url)
    
    file = request.files['file']
    
    # 如果用户没有选择文件
    if file.filename == '':
        flash('请选择要上传的文件', 'error')
        return redirect(url_for('index'))
    
    # 检查文件类型
    if not allowed_file(file.filename):
        flash('只支持.xmind格式的文件', 'error')
        return redirect(url_for('index'))
    
    try:
        # 生成唯一文件名
        file_id = str(uuid.uuid4())
        original_filename = secure_filename(file.filename)
        
        # 将文件内容读取到内存
        file_content = file.read()
        
        # 将文件内容保存到临时文件进行解析
        temp_xmind_path = os.path.join(app.config['UPLOAD_FOLDER'], f"temp_{file_id}.xmind")
        with open(temp_xmind_path, 'wb') as f:
            f.write(file_content)
        
        # 解析XMind文件
        from xmind_parser import XMindParser
        parser = XMindParser(temp_xmind_path)
        test_cases = parser.get_test_cases()
        
        # 在内存中创建Excel文件
        converter = ExcelConverter()
        excel_stream = converter.create_excel_in_memory(test_cases)
        
        # 清理临时文件
        os.remove(temp_xmind_path)
        
        # 生成下载文件名
        download_filename = original_filename.replace('.xmind', '.xlsx')
        
        # 直接返回文件下载
        return send_file(
            excel_stream,
            as_attachment=True,
            download_name=download_filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        # 清理临时文件（如果有）
        if 'temp_xmind_path' in locals() and os.path.exists(temp_xmind_path):
            os.remove(temp_xmind_path)
            
        flash(f'转换失败：{str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/download/<file_id>')
def download_file(file_id):
    """下载转换后的Excel文件"""
    try:
        excel_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}.xlsx")
        
        if not os.path.exists(excel_path):
            flash('文件不存在或已过期', 'error')
            return redirect(url_for('index'))
        
        # 生成下载文件名
        download_filename = f"converted_{file_id}.xlsx"
        
        return send_file(
            excel_path,
            as_attachment=True,
            download_name=download_filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        flash(f'下载失败：{str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/cleanup')
def cleanup():
    """清理上传的文件（可选功能）"""
    try:
        # 清理超过1小时的文件
        now = datetime.now()
        for filename in os.listdir(app.config['UPLOAD_FOLDER']):
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file_time = datetime.fromtimestamp(os.path.getctime(file_path))
            
            # 删除超过1小时的文件
            if (now - file_time).total_seconds() > 3600:
                os.remove(file_path)
        
        return '清理完成'
    except Exception as e:
        return f'清理失败：{str(e)}'

@app.errorhandler(413)
def too_large(e):
    """处理文件过大错误"""
    flash('文件大小超过限制（最大16MB）', 'error')
    return redirect(url_for('index'))

@app.errorhandler(404)
def not_found(e):
    """处理404错误"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(e):
    """处理500错误"""
    flash('服务器内部错误，请稍后重试', 'error')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)