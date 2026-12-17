# Ví dụ từng bước: "Bỏ qua nếu trùng" (QĐ 1)

Tài liệu này minh họa chức năng "Bỏ qua nếu trùng" (`skipWhenDuplicate`, hàm `removeDuplicateSteps`) bằng ví dụ chạy từng bước, để so sánh v3.0.2 với Phú Long và chốt QĐ 1 trong `CHOT-QUYET-DINH-PL.xlsx`.

**Cách các ví dụ được tính:** mình đọc code ở `origin/v3.0.2` và `origin/V4.PL.0` rồi mô phỏng lại đúng logic đó ngoài hệ thống. Chưa chạy trên hệ thống thật. Muốn chắc thì tạo vài luồng mẫu trên môi trường test và so kết quả.

---

## 1. Chức năng làm gì

Mỗi bước của luồng phê duyệt có ô tích **"Bỏ qua nếu trùng"** (ký hiệu **✔**; bước không tích ký hiệu **✘**).

Bước có ✔ sẽ bị bỏ (hoặc bị bớt người) nếu người duyệt của nó **cũng xuất hiện ở một bước sau**, vì người đó sẽ duyệt ở bước sau rồi.

Hàm chạy **từ bước cuối ngược lên bước đầu** (từ dưới lên). Với mỗi bước nó hỏi: "những ai đã xuất hiện ở các bước phía sau?" rồi loại những người đó khỏi bước hiện tại. Cuối cùng các bước còn lại được đánh số lại 1, 2, 3...

Điểm khác nhau giữa các bản nằm ở câu hỏi **"bước sau nào được tính là đã xuất hiện?"**:

| Công thức | Bước sau nào được tính | Chỗ cài đặt |
|---|---|---|
| **F1** | Chỉ bước sau **có ✔** | BE v3.0.2 (`workflow-start.service.ts:771`); FE Phú Long (`misc/workflow-step.ts`, `workflow-rule-service.ts:847`) |
| **F2** | **Mọi** bước sau (✔ hay ✘) | FE v3.0.2 (`workflow-rule-service.ts:1273`, `00.RFADetail.tsx:2824`) |
| **F3** | Như F2, **nhưng** nếu người của bước này trùng với một bước sau **✘** thì giữ nguyên cả bước | BE Phú Long (`workflow-start.service.ts:760`, hàm `hasConflictWithNonSkippable`) |

Ghi chú: **FE = xem trước luồng** trên màn hình, **BE = chạy thật khi trình**. Trong v3.0.2 hai bên đang dùng hai công thức khác nhau (FE F2, BE F1).

---

## 2. Ví dụ A: `An✔ | Bình✔ | An✘`

Luồng gốc:

| Bước | Người duyệt | Bỏ qua nếu trùng |
|---|---|---|
| 1 | An | ✔ |
| 2 | Bình | ✔ |
| 3 | An | ✘ |

### F1 (BE v3.0.2, FE Phú Long): chạy từ dưới lên

1. **Bước 3 (An, ✘):** không tích nên giữ nguyên. Bước ✘ không đóng góp vào danh sách "đã thấy" (chỉ tính bước ✔ phía sau).
   Đã thấy = { } .
2. **Bước 2 (Bình, ✔):** Bình chưa thấy → giữ. Đã thấy = { Bình }.
3. **Bước 1 (An, ✔):** An chưa thấy (bước 3 là ✘ nên không tính) → giữ.

**Kết quả:** `An → Bình → An` (3 bước). An duyệt hai lần.

### F2 (FE v3.0.2): chạy từ dưới lên

1. **Bước 3 (An, ✘):** giữ nguyên. Nhưng F2 tính mọi bước sau, nên đã thấy = { An }.
2. **Bước 2 (Bình, ✔):** Bình chưa thấy → giữ. Đã thấy = { An, Bình }.
3. **Bước 1 (An, ✔):** An đã thấy ở bước 3 → bước 1 rỗng → **bỏ cả bước 1**.

**Kết quả:** `Bình → An` (2 bước). An chỉ duyệt một lần.

### F3 (BE Phú Long): chạy từ dưới lên

1. **Bước 3 (An, ✘):** giữ nguyên.
2. **Bước 2 (Bình, ✔):** Bình không trùng bước ✘ nào phía sau → xét "đã thấy": chưa → giữ.
3. **Bước 1 (An, ✔):** An **trùng với bước 3 là ✘** → giữ nguyên bước 1 (chuỗi bỏ qua bị gãy).

**Kết quả:** `An → Bình → An` (3 bước), giống F1.

### Hậu quả trong v3.0.2

- Màn hình xem trước (FE, F2) báo luồng còn **2 bước**: `Bình → An`.
- Khi trình, hệ thống (BE, F1) tạo **3 bước**: `An → Bình → An`.
- Người dùng thấy một luồng, hệ thống chạy luồng khác.

---

## 3. Ví dụ B: `An+Bình✔ | Bình✘`

Một bước có nhiều người duyệt.

| Bước | Người duyệt | Bỏ qua nếu trùng |
|---|---|---|
| 1 | An, Bình | ✔ |
| 2 | Bình | ✘ |

- **F1:** bước 2 là ✘ nên không tính. Bước 1 giữ nguyên `An + Bình`. → `An+Bình → Bình`.
- **F2:** bước 2 có Bình nên Bình bị loại khỏi bước 1, còn An. → `An → Bình`.
- **F3:** bước 1 trùng bước 2 (✘) nên giữ nguyên bước 1. → `An+Bình → Bình`.

F2 là bản duy nhất bớt Bình khỏi bước 1.

---

## 4. Ví dụ C (ba bản cho ba kết quả khác nhau): `An+Bình✔ | An✔ | Bình✘`

| Bước | Người duyệt | Bỏ qua nếu trùng |
|---|---|---|
| 1 | An, Bình | ✔ |
| 2 | An | ✔ |
| 3 | Bình | ✘ |

### F1: chạy từ dưới lên

1. **Bước 3 (Bình, ✘):** giữ nguyên, không đóng góp vào "đã thấy". Đã thấy = { }.
2. **Bước 2 (An, ✔):** An chưa thấy → giữ. Đã thấy = { An }.
3. **Bước 1 (An + Bình, ✔):** An đã thấy ở bước 2 → loại An. Bình chưa thấy (bước 3 là ✘) → còn Bình. **Bước 1 = Bình.**

**Kết quả:** `Bình → An → Bình`.

### F2: chạy từ dưới lên

1. **Bước 3 (Bình, ✘):** giữ nguyên. Đã thấy = { Bình }.
2. **Bước 2 (An, ✔):** An chưa thấy → giữ. Đã thấy = { Bình, An }.
3. **Bước 1 (An + Bình, ✔):** An đã thấy, Bình đã thấy → rỗng → **bỏ cả bước 1**.

**Kết quả:** `An → Bình`.

### F3: chạy từ dưới lên

1. **Bước 3 (Bình, ✘):** giữ nguyên.
2. **Bước 2 (An, ✔):** An không trùng bước ✘ nào phía sau (bước ✘ sau chỉ có Bình) → xét đã thấy = { Bình }: An chưa thấy → giữ.
3. **Bước 1 (An + Bình, ✔):** Bình **trùng bước 3 (✘)** → giữ nguyên cả bước 1, không bớt ai.

**Kết quả:** `An+Bình → An → Bình`.

| Bản | Bước 1 | Số bước | Kết quả |
|---|---|---|---|
| F1 | còn Bình | 3 | Bình → An → Bình |
| F2 | bỏ hẳn | 2 | An → Bình |
| F3 | An + Bình | 3 | An+Bình → An → Bình |

---

## 5. Bảng tổng hợp các ví dụ

Ký hiệu như trên. `+` là nhiều người trong một bước.

| Luồng gốc | F1 (BE v3.0.2, FE PL) | F2 (FE v3.0.2) | F3 (BE PL) |
|---|---|---|---|
| A: An✔ \| Bình✔ \| An✘ | An → Bình → An | Bình → An | An → Bình → An |
| B: An+Bình✔ \| Bình✘ | An+Bình → Bình | An → Bình | An+Bình → Bình |
| C: An+Bình✔ \| An✔ \| Bình✘ | Bình → An → Bình | An → Bình | An+Bình → An → Bình |
| D: An✔ \| An✔ | An | An | An |
| E: An✔ \| Bình✔ \| An✔ | Bình → An | Bình → An | Bình → An |
| F: An✘ \| An✔ | An → An | An → An | An → An |

Ví dụ D và E: khi mọi bước trùng đều có ✔ thì ba bản cho cùng kết quả. Khác nhau chỉ xuất hiện khi trong chuỗi có bước **✘**. Ví dụ F: bước ✘ ở trên không bị bỏ vì chỉ bước ✔ mới bị bỏ khi trùng bước sau.

---

## 6. Ca đặc biệt: bước ✔ nhưng không có người duyệt

Ví dụ: bước ✔ mà quy tắc chọn người duyệt không ra ai (danh sách rỗng).

- **FE (cả hai nhánh):** giữ bước (có guard `approvers.length > 0`, hoặc điều kiện `!unique.length && approvers.length` ở `workflow-rule-service.ts`).
- **BE (cả hai nhánh):** bỏ bước, vì chỉ kiểm `uniqueApprovers.length === 0` mà không xét danh sách gốc có rỗng không.

Đây là một chỗ lệch nữa giữa FE và BE. Mình đọc từ code, chưa gặp ca thật.

---

## 7. Điều này nghĩa là gì khi merge

| Việc | Hiện tại | Nếu chọn F1 cho mọi chỗ (đề xuất) |
|---|---|---|
| FE v3.0.2 `workflow-rule-service.ts` | F2 | đổi sang F1 |
| FE v3.0.2 `00.RFADetail.tsx` (viết trực tiếp) | F2 | đổi sang F1, hoặc import hàm dùng chung |
| FE Phú Long | F1 | giữ |
| BE v3.0.2 | F1 | giữ |
| BE Phú Long (F3) | F3 | bỏ `hasConflictWithNonSkippable` để về F1 |

**Thay đổi hành vi nếu chọn F1:**
- Phía v3.0.2 (xem trước): ví dụ A chuyển từ "Bình → An" thành "An → Bình → An". Xem trước khớp với kết quả BE chạy thật.
- Phía Phú Long (chạy thật): ví dụ C chuyển từ "An+Bình → An → Bình" thành "Bình → An → Bình".

**Cần hỏi BA hoặc Phú Long:** với luồng kiểu ví dụ A, người dùng muốn An duyệt hai lần (F1/F3) hay chỉ một lần (F2)? Từ đó chốt công thức. Nếu muốn "chỉ một lần" thì phải chọn F2 và sửa luôn BE.

## 8. Lịch sử task (để biết ai sửa gì)

- Phú Long: Task 116189 (FE, tạo `misc/workflow-step.ts`), Bug 114517 (đưa FE về F1), Task 116739 (BE, thêm `hasConflictWithNonSkippable`).
- v3.0.2: Bug 111257 và Bug 106074 (FE chuyển sang F2). Hai bug này cũng có mặt ở nhánh Phú Long; Phú Long từng có F2 rồi đảo lại bằng Bug 114517.
