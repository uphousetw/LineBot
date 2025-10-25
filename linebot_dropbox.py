"""
LINE Bot - Dropbox 檔案自動儲存系統
接收 LINE 上傳的檔案並自動儲存到 Dropbox
"""

import os
import tempfile
from datetime import datetime
from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import (
    MessageEvent, 
    TextMessage, 
    TextSendMessage,
    ImageMessage,
    VideoMessage,
    AudioMessage,
    FileMessage
)
import dropbox
from dropbox.exceptions import AuthError, ApiError
import requests

app = Flask(__name__)

# LINE Bot 設定
LINE_CHANNEL_ACCESS_TOKEN = os.environ.get('LINE_CHANNEL_ACCESS_TOKEN', 'YOUR_LINE_CHANNEL_ACCESS_TOKEN')
LINE_CHANNEL_SECRET = os.environ.get('LINE_CHANNEL_SECRET', 'YOUR_LINE_CHANNEL_SECRET')

# Dropbox 設定
DROPBOX_ACCESS_TOKEN = os.environ.get('DROPBOX_ACCESS_TOKEN', 'YOUR_DROPBOX_ACCESS_TOKEN')
DROPBOX_FOLDER = os.environ.get('DROPBOX_FOLDER', '/LineBot_Files')  # Dropbox 儲存資料夾

line_bot_api = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(LINE_CHANNEL_SECRET)

# 初始化 Dropbox 客戶端
dbx = dropbox.Dropbox(DROPBOX_ACCESS_TOKEN)

def verify_dropbox_token():
    """驗證 Dropbox Token 是否有效"""
    try:
        dbx.users_get_current_account()
        print("✅ Dropbox 連線成功")
        return True
    except AuthError:
        print("❌ Dropbox Token 無效")
        return False
    except Exception as e:
        print(f"❌ Dropbox 連線錯誤: {e}")
        return False

def create_dropbox_folder():
    """建立 Dropbox 資料夾（如果不存在）"""
    try:
        dbx.files_get_metadata(DROPBOX_FOLDER)
        print(f"✅ Dropbox 資料夾已存在: {DROPBOX_FOLDER}")
    except:
        try:
            dbx.files_create_folder_v2(DROPBOX_FOLDER)
            print(f"✅ 已建立 Dropbox 資料夾: {DROPBOX_FOLDER}")
        except Exception as e:
            print(f"❌ 建立資料夾失敗: {e}")

def download_line_content(message_id, line_bot_api):
    """從 LINE 下載檔案內容"""
    try:
        message_content = line_bot_api.get_message_content(message_id)
        return message_content
    except Exception as e:
        print(f"下載 LINE 內容失敗: {e}")
        return None

def upload_to_dropbox(file_content, filename, user_id):
    """上傳檔案到 Dropbox"""
    try:
        # 建立包含使用者ID和時間戳的檔案路徑
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_extension = os.path.splitext(filename)[1] if '.' in filename else ''
        
        # 建立使用者專屬資料夾
        user_folder = f"{DROPBOX_FOLDER}/{user_id}"
        try:
            dbx.files_get_metadata(user_folder)
        except:
            dbx.files_create_folder_v2(user_folder)
        
        # 完整檔案路徑
        dropbox_path = f"{user_folder}/{timestamp}_{filename}"
        
        # 上傳到 Dropbox
        file_data = b''
        for chunk in file_content.iter_content():
            file_data += chunk
            
        result = dbx.files_upload(
            file_data,
            dropbox_path,
            mode=dropbox.files.WriteMode.add,
            autorename=True
        )
        
        # 建立分享連結
        try:
            shared_link = dbx.sharing_create_shared_link_with_settings(dropbox_path)
            share_url = shared_link.url
        except ApiError as e:
            # 如果連結已存在，取得現有連結
            if e.error.is_shared_link_already_exists():
                links = dbx.sharing_list_shared_links(path=dropbox_path)
                if links.links:
                    share_url = links.links[0].url
                else:
                    share_url = "無法建立分享連結"
            else:
                share_url = "無法建立分享連結"
        
        return {
            'success': True,
            'path': dropbox_path,
            'size': result.size,
            'share_url': share_url
        }
    except Exception as e:
        print(f"上傳到 Dropbox 失敗: {e}")
        return {
            'success': False,
            'error': str(e)
        }

def get_file_type_and_name(event):
    """根據訊息類型取得檔案類型和名稱"""
    if isinstance(event.message, ImageMessage):
        return 'image', f"image_{event.message.id}.jpg"
    elif isinstance(event.message, VideoMessage):
        return 'video', f"video_{event.message.id}.mp4"
    elif isinstance(event.message, AudioMessage):
        return 'audio', f"audio_{event.message.id}.m4a"
    elif isinstance(event.message, FileMessage):
        return 'file', event.message.file_name
    else:
        return None, None

@app.route("/callback", methods=['POST'])
def callback():
    """LINE Webhook 回調"""
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)
    
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    
    return 'OK'

@handler.add(MessageEvent, message=(ImageMessage, VideoMessage, AudioMessage, FileMessage))
def handle_file_message(event):
    """處理檔案訊息（圖片、影片、音訊、檔案）"""
    user_id = event.source.user_id
    message_id = event.message.id
    
    # 取得檔案類型和名稱
    file_type, filename = get_file_type_and_name(event)
    
    if not file_type:
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text="❌ 無法識別檔案類型")
        )
        return
    
    # 回覆處理中訊息
    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=f"📥 正在處理您的{file_type}檔案，請稍候...")
    )
    
    try:
        # 下載 LINE 內容
        message_content = download_line_content(message_id, line_bot_api)
        
        if not message_content:
            line_bot_api.push_message(
                user_id,
                TextSendMessage(text="❌ 無法下載檔案")
            )
            return
        
        # 上傳到 Dropbox
        result = upload_to_dropbox(message_content, filename, user_id)
        
        if result['success']:
            # 格式化檔案大小
            size_kb = result['size'] / 1024
            size_str = f"{size_kb:.2f} KB" if size_kb < 1024 else f"{size_kb/1024:.2f} MB"
            
            success_message = (
                f"✅ 檔案上傳成功！\n\n"
                f"📁 檔案名稱: {filename}\n"
                f"📊 檔案大小: {size_str}\n"
                f"📍 儲存路徑: {result['path']}\n"
                f"🔗 分享連結: {result['share_url']}"
            )
            line_bot_api.push_message(
                user_id,
                TextSendMessage(text=success_message)
            )
        else:
            line_bot_api.push_message(
                user_id,
                TextSendMessage(text=f"❌ 上傳失敗: {result['error']}")
            )
            
    except Exception as e:
        error_message = f"❌ 處理過程發生錯誤: {str(e)}"
        line_bot_api.push_message(
            user_id,
            TextSendMessage(text=error_message)
        )
        print(f"Error: {e}")

@handler.add(MessageEvent, message=TextMessage)
def handle_text_message(event):
    """處理文字訊息"""
    text = event.message.text.lower()
    user_id = event.source.user_id
    
    if text in ['help', '幫助', '說明', '/help']:
        help_message = (
            "📚 LINE Bot - Dropbox 檔案儲存系統\n\n"
            "🔹 支援檔案類型：\n"
            "  • 圖片 (JPG, PNG, GIF)\n"
            "  • 影片 (MP4, MOV)\n"
            "  • 音訊 (M4A, MP3)\n"
            "  • 一般檔案 (PDF, DOC, etc.)\n\n"
            "🔹 使用方式：\n"
            "  直接傳送檔案給我，我會自動儲存到 Dropbox\n\n"
            "🔹 指令：\n"
            "  • help / 幫助 - 顯示此說明\n"
            "  • list / 列表 - 查看最近上傳的檔案\n"
            "  • status / 狀態 - 檢查系統狀態\n\n"
            "💡 所有檔案都會儲存在您的專屬資料夾中"
        )
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=help_message)
        )
    
    elif text in ['list', '列表', '/list']:
        try:
            # 列出使用者最近的檔案
            user_folder = f"{DROPBOX_FOLDER}/{user_id}"
            result = dbx.files_list_folder(user_folder)
            
            if result.entries:
                files_list = "📂 您最近上傳的檔案：\n\n"
                for idx, entry in enumerate(result.entries[:10], 1):
                    if isinstance(entry, dropbox.files.FileMetadata):
                        size_kb = entry.size / 1024
                        size_str = f"{size_kb:.1f}KB" if size_kb < 1024 else f"{size_kb/1024:.1f}MB"
                        files_list += f"{idx}. {entry.name} ({size_str})\n"
                
                if len(result.entries) > 10:
                    files_list += f"\n...還有 {len(result.entries)-10} 個檔案"
            else:
                files_list = "📂 您還沒有上傳任何檔案"
                
            line_bot_api.reply_message(
                event.reply_token,
                TextSendMessage(text=files_list)
            )
        except:
            line_bot_api.reply_message(
                event.reply_token,
                TextSendMessage(text="📂 您還沒有上傳任何檔案")
            )
    
    elif text in ['status', '狀態', '/status']:
        # 檢查系統狀態
        dropbox_status = "✅ 正常" if verify_dropbox_token() else "❌ 異常"
        status_message = (
            f"🤖 系統狀態\n\n"
            f"LINE Bot: ✅ 正常\n"
            f"Dropbox: {dropbox_status}\n"
            f"儲存路徑: {DROPBOX_FOLDER}"
        )
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=status_message)
        )
    
    else:
        # 預設回覆
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(
                text="👋 歡迎使用檔案儲存服務！\n"
                     "請直接傳送檔案給我，或輸入 'help' 查看說明。"
            )
        )

@app.route("/")
def home():
    """首頁路由"""
    return """
    <h1>LINE Bot - Dropbox 檔案儲存系統</h1>
    <p>Status: Running ✅</p>
    <ul>
        <li>將檔案傳送到 LINE Bot</li>
        <li>自動儲存到 Dropbox</li>
        <li>取得分享連結</li>
    </ul>
    """

if __name__ == "__main__":
    # 啟動時驗證設定
    print("🚀 啟動 LINE Bot - Dropbox 檔案儲存系統")
    
    if verify_dropbox_token():
        create_dropbox_folder()
    else:
        print("⚠️ 請設定正確的 Dropbox Token")
    
    # 啟動 Flask 應用
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
