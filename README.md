# 🗺️ Hệ Thống Gợi Ý Du Lịch Thông Minh (Neo4j GDS + Flask + React)

Hệ thống sử dụng Neo4j Graph Data Science (GDS) algorithms để tìm kiếm và gợi ý địa điểm du lịch với các tính năng:

- **🔍 Tìm kiếm linh hoạt**: Theo thành phố, tỉnh, địa điểm, hoặc gói du lịch
- **🏆 PageRank**: Xếp hạng địa điểm bằng thuật toán GDS PageRank
- **🏘️ Community Detection**: Phân nhóm địa điểm bằng Louvain và Label Propagation
- **🎯 Collaborative Filtering**: Gợi ý dựa trên người dùng tương tự
- **🗺️ Bản đồ tương tác**: Hiển thị kết quả trên bản đồ

## Chạy nhanh bằng Docker

1. Cài Docker Desktop.
2. Ở thư mục gốc chạy:
```bash
docker compose up -d --build
```
- Neo4j Browser: `http://localhost:7474` (user/pass: neo4j/password)
- API Flask: `http://localhost:5000`
- Frontend: `http://localhost:3000`

**Lưu ý**: Đảm bảo Neo4j đã cài đặt GDS plugin trước khi chạy.

## API Endpoints

### Cơ bản
- `GET /api/health` - Kiểm tra trạng thái API
- `GET /api/top-places?limit=10` - Top địa điểm (GDS PageRank)

### Tìm kiếm linh hoạt
- `GET /api/search?q=<query>&type=<city|province|place|package|all>&limit=20`
  - `q`: Từ khóa tìm kiếm
  - `type`: Loại tìm kiếm (city, province, place, package, all)
  - `limit`: Số lượng kết quả
  
- `GET /api/search-ranked?q=<query>&limit=30`  
  - Tìm kiếm có chấm điểm mức độ khớp (exact/startsWith/contains) và khử trùng lặp
  - Sắp xếp theo `score` rồi `rating_count` rồi `name`

### Community Detection
- `GET /api/communities?algorithm=<louvain|label_propagation>&limit=20`
  - `algorithm`: Thuật toán phân nhóm
  - `limit`: Số lượng kết quả

### Gợi ý
- `GET /api/cities?q=<query>&limit=100` - Liệt kê cities và số lượng places
- `GET /api/provinces?q=<query>&limit=100` - Liệt kê provinces, số city và số place
- `GET /api/data-quality` - Báo cáo chất lượng dữ liệu (place thiếu city, city thiếu province...)
- `GET /api/recommend/<userId>?k=5&limit=5` - Gợi ý cho người dùng (collaborative filtering)
- `GET /api/popular-recommendations?limit=10` - Gợi ý phổ biến (dành cho người dùng vô danh)

## Chạy local (không Docker)

Yêu cầu: cài Neo4j với GDS plugin, nạp dữ liệu.

Backend:
```bash
cd backend
python -m venv .venv
. .venv/Scripts/activate  # PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
set NEO4J_URI=bolt://127.0.0.1:7687
set NEO4J_USER=neo4j
set NEO4J_PASS=Vonguyen123@
python app.py
```

## Frontend (Vite React)

Chạy frontend:
```bash
cd frontend
npm install
npm run dev
```

- Mặc định frontend chạy `http://localhost:3000`
- Đặt biến môi trường (tuỳ chọn) trong file `.env` của frontend:
```
VITE_API_BASE=http://localhost:5000
```

### Tính năng Frontend

#### 🔍 Tab Tìm Kiếm
- **Tìm kiếm thông minh**: Theo thành phố, tỉnh, địa điểm, hoặc gói du lịch
- **Tìm kiếm phổ biến**: Quick search buttons cho Jakarta, Bali, Yogyakarta, etc.
- **Hiển thị đẹp**: Kết quả với thông tin chi tiết, tọa độ, và mô tả
- **Bản đồ tương tác**: Tự động cập nhật bản đồ với kết quả tìm kiếm

#### 🏘️ Tab Phân Nhóm
- **Community Detection**: Sử dụng thuật toán Louvain hoặc Label Propagation
- **Hiển thị đẹp**: Grid layout với cards cho từng nhóm
- **Phân tích cộng đồng**: Nhóm các địa điểm liên quan theo thuật toán GDS

#### 🎯 Tab Gợi Ý Phổ Biến
- **Không cần User ID**: Dành cho người dùng vô danh
- **Dựa trên rating cao**: Địa điểm có rating >= 4.0 và >= 2 đánh giá
- **Hiển thị chi tiết**: Tên, rating, số lượng đánh giá, mô tả
- **Tự động cập nhật bản đồ**: Hiển thị các địa điểm được gợi ý

#### ⭐ Tab Top Địa Điểm
- **GDS PageRank**: Sử dụng thuật toán PageRank của Neo4j GDS
- **Hiển thị đẹp**: Cards với ranking, tên địa điểm, và điểm PageRank
- **Xếp hạng thông minh**: Địa điểm được xếp hạng theo độ quan trọng trong graph

#### 🗺️ Bản Đồ Tương Tác
- Hiển thị tất cả kết quả trên bản đồ
- Marker với popup thông tin
- Tự động zoom và center

## Cấu trúc dự án
```
├── backend/
│   ├── app.py                 # Flask API server
│   ├── config.py             # Cấu hình
│   ├── services/
│   │   └── neo4j_service.py  # Neo4j GDS service
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── api.js            # API client
│   │   └── App.jsx           # Main app
│   └── package.json
└── docker-compose.yml
```

## GDS Algorithms Sử Dụng

### PageRank
```cypher
CALL gds.pageRank.stream('places-graph')
YIELD nodeId, score
RETURN gds.util.asNode(nodeId).placeName AS name, score AS rank
```

### Community Detection (Louvain)
```cypher
CALL gds.louvain.stream('places-graph')
YIELD nodeId, communityId
RETURN gds.util.asNode(nodeId).placeName AS name, communityId
```

### Community Detection (Label Propagation)
```cypher
CALL gds.labelPropagation.stream('places-graph')
YIELD nodeId, communityId
RETURN gds.util.asNode(nodeId).placeName AS name, communityId
```

## Schema Database

Hệ thống sử dụng schema Neo4j với các nodes và relationships sau:

### Nodes:
- **Place**: Địa điểm du lịch
- **User**: Người dùng
- **City**: Thành phố
- **Province**: Tỉnh/Thành phố
- **Package**: Gói du lịch

### Relationships:
- `(:User)-[:RATED {score}]->(:Place)` - Người dùng đánh giá địa điểm
- `(:Package)-[:INCLUDES]->(:Place)` - Gói du lịch bao gồm địa điểm
- `(:User)-[:LIVES_IN]->(:Province)` - Người dùng sống ở tỉnh
- `(:City)-[:BELONGS_TO]->(:Province)` - Thành phố thuộc tỉnh
- `(:Place)-[:LOCATED_IN]->(:City)` - Địa điểm nằm trong thành phố

### Place Node Properties:
- **Required**: `placeName` (string) - Tên địa điểm
- **Optional**: `latitude`, `longitude` (number) - Tọa độ địa lý
- **Optional**: `description` (string) - Mô tả địa điểm

**Lưu ý**: Nếu không có `latitude`/`longitude`, bản đồ sẽ không hiển thị markers nhưng các tính năng khác vẫn hoạt động bình thường.

## Ghi chú
- Đảm bảo Neo4j đã cài đặt GDS plugin
- Graph projection được tạo tự động khi khởi động với tất cả relationships
- Sửa `CORS_ORIGINS` nếu frontend chạy ở domain khác
- Dữ liệu cần có đúng schema relationships như mô tả trên
