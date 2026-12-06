# CO1007 A* — bộ test chung

500 testcase cho 5 hàm của BTL A* (CTRR HK261). Repo **chỉ có test, không có lời giải**.

## Chạy

Cần `g++` và Python 3.

```bash
git clone https://github.com/caoTayTang/co1007-astar-tests && cd co1007-astar-tests
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/pytest -n 8 --code=/đường/dẫn/tới/bài/của/bạn
```

`--code` là thư mục chứa `Algo.h`, `Algo.cpp`, `PathNode.h`, `PathNode.cpp`. Không cần `main.cpp`: runner (`harness/runner.cpp`) tự đọc input và in kết quả bằng đúng hàm `printPath` trong đề.

Một vài lệnh hay dùng:

```bash
.venv/bin/pytest -n 8 --code=... -k "t4_"            # chỉ Task 4
.venv/bin/pytest -n 8 --code=... -k "test_valid"     # chỉ kiểm tra tính đúng
.venv/bin/pytest --code=... -k "t5_007" -x           # xem chi tiết một case
```

## Mỗi case có hai test

| Test | Kiểm tra gì | Fail nghĩa là |
|---|---|---|
| `test_valid` | Kiểm tra độc lập bằng Python, không dựa vào lời giải nào: đường đi hợp lệ (có cạnh, không vào vật cản, không cắt góc ở Task 4…), g/h/f/pSafe đúng công thức, và **đường phải tối ưu** khi h không đoán quá (so với Dijkstra) | Sai thật |
| `test_exact` | Output giống từng ký tự với `tests/output/taskN/<id>.txt` (sinh từ một bài đã qua toàn bộ testcase LMS, kể cả test ẩn) | Nếu `test_valid` vẫn qua: khác **quy ước** (xem dưới) |

## Cấu trúc

```
tests/
├── cases.json          # mô tả từng case
├── input/task1..5/     # t1_001.txt … (đọc bởi harness/runner.cpp)
└── output/task1..5/    # output mẫu cùng tên
```

## Các case

| Task | Whitebox (edge case, decision, tie-break) | Random |
|---|---|---|
| 1 Mesh | 20 | 80 |
| 2 AUV 3D | 24 (8 kịch bản × 3 mode) | 76 |
| 3 Rủi ro | 21 | 79 |
| 4 Game | 23 | 77 |
| 5 PCB | 24 | 76 |

Mô tả từng case nằm trong `tests/cases.json` (và hiện ra khi test fail). Ví dụ whitebox: start == goal, goal không tới được, phí nghẽn đổi đường, w_min < 1, chia nguyên `|Δz|/100`, λ ngay điểm hoà, cạnh rủi ro 1, cắt góc bị chặn (Task 4) / được phép (Task 5), Up → Up-Right có tính uốn, lưới 100×100, 4×25…

## Quy ước mà output mẫu dùng

Theo đề và Q&A của môn:

- Task 1: đồ thị vô hướng; degree = số phần tử dương trên hàng (không tính đường chéo); phí nghẽn tính theo đỉnh đích: `w(u,v) + 0.1·deg(v)`; h = (số cạnh ít nhất tới goal) × (trọng số cạnh nhỏ nhất).
- Task 2: name `"(x,y,z)"`; chi phí `w·(1 + |Δz|/100)`; mode 1/2/3 = Manhattan/Euclid/Chebyshev.
- Task 3: name `"(x,y)"`; chi phí `d + λ·risk`; cạnh tồn tại khi `dist > 0`; pSafe tích luỹ từ start.
- Task 4: 8 hướng, chi phí theo ô đi vào (0 → 1.0, 2 → 2.0), chéo × 1.5, **không** cắt góc; mỗi bước một node tên là hướng (`Up`, `Down-Right`…), **không có node start**.
- Task 5: lưới chỉ có 0/1; 8 hướng, thẳng 1.0, chéo 1.5, **cho** cắt góc; +0.5 mỗi lần đổi hướng (bước đầu không tính); name `"(r, c)"` có dấu cách, **có node start**.

Những quy ước sau chưa được xác nhận trên LMS, nên fail ở các case này chưa chắc là sai:

- start == goal: Task 1–3 và Task 5 trả 1 node; Task 4 trả danh sách rỗng.
- Tie-break khi f bằng nhau: h nhỏ hơn trước, rồi node vào open set trước.

## Tie-break: kết quả `x` (xfail)

Đề không quy định chọn node nào khi f bằng nhau. 33 case (đánh dấu `"tie_sensitive": true` trong `cases.json`) có nhiều đường rẻ như nhau, nên đường in ra phụ thuộc quy tắc tie-break. Các case này được tìm bằng cách chạy 4 quy tắc khác (id nhỏ trước, vào trước ra trước, vào sau ra trước, h nhỏ rồi vào sau ra trước): output khác nhau thì đánh dấu.

Ở các case này, nếu output khác mẫu **nhưng đường vẫn hợp lệ và tối ưu**, pytest báo `x` (xfail) chứ không báo fail. Ví dụ quy tắc "id nhỏ trước" cho `977 passed, 23 xfailed`. Đường sai thì vẫn fail như thường.

Testcase LMS của môn có thể không có trường hợp hoà như vậy, nên `x` không có nghĩa là bài sẽ sai trên LMS.

## Cho người bảo trì

```bash
python3 gen.py                                   # sinh lại tests/input (seed cố định)
.venv/bin/python make_expected.py --ref <bài tham chiếu>   # sinh tests/output
```
