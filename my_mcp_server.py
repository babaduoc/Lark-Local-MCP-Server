import os
import json
import requests
from mcp.server.fastmcp import FastMCP

# Khởi tạo Server
mcp = FastMCP("Lark_Local_Agent")

# ==========================================
# PHẦN 1: CÔNG CỤ ĐỌC THƯ MỤC TRÊN MÁY TÍNH
# ==========================================

@mcp.tool()
def list_local_files(directory_path: str) -> str:
    """Liệt kê tất cả các file trong một thư mục dự án trên PC."""
    try:
        files = os.listdir(directory_path)
        return f"Danh sách file trong {directory_path}:\n" + "\n".join(files)
    except Exception as e:
        return f"Lỗi khi mở thư mục: {str(e)}"

@mcp.tool()
def read_local_file(file_path: str) -> str:
    """Đọc nội dung của một file code hoặc text cụ thể trên PC."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return f"--- NỘI DUNG FILE: {file_path} ---\n{content}"
    except Exception as e:
        return f"Lỗi đọc file: {str(e)}"

# ==========================================
# PHẦN 2: CÔNG CỤ KẾT NỐI VỚI LARK
# ==========================================

# Lấy thông tin xác thực từ cấu hình
LARK_APP_ID = os.environ.get("LARK_APP_ID", "")
LARK_APP_SECRET = os.environ.get("LARK_APP_SECRET", "")

def get_lark_token():
    """Hàm phụ trợ: Lấy chìa khóa (Access Token) từ Lark."""
    url = "https://open.larksuite.com/open-apis/auth/v3/tenant_access_token/internal"
    payload = {
        "app_id": LARK_APP_ID,
        "app_secret": LARK_APP_SECRET
    }
    response = requests.post(url, json=payload)
    if response.status_code == 200:
        return response.json().get("tenant_access_token")
    return None

@mcp.tool()
def search_lark_docs(query: str) -> str:
    """Tìm kiếm tên các tài liệu Doc/Sheet/Bitable trên Lark."""
    token = get_lark_token()
    if not token:
        return "Lỗi: Không lấy được Lark Token. Hãy kiểm tra lại APP_ID và APP_SECRET."
    
    # URL tìm kiếm (bạn cần cấp quyền cho App trên Lark Developer)
    url = f"https://open.larksuite.com/open-apis/suite/docs-api/search/object?search_key={query}"
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.post(url, headers=headers, json={"search_key": query})
    
    # Ở đây chúng ta chỉ trả về dạng thô (text) để AI tự đọc hiểu nội dung JSON gửi về
    if response.status_code == 200:
        return json.dumps(response.json(), ensure_ascii=False, indent=2)
    else:
        return f"Lỗi gọi API: {response.text}"

if __name__ == "__main__":
    # Bắt đầu chạy server
    mcp.run(transport='stdio')
