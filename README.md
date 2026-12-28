# llmcontam-lab

Mô hình đồ chơi **exact** (toàn bộ số hữu tỉ `fractions.Fraction`, không
float trong lõi) về **nhận dạng từng phần (partial identification)** hồ sơ
cộng đồng khi dữ liệu bị nhiễm bài đăng do LLM sinh: hồ sơ chủ đề quan sát
được là hỗn hợp của hồ sơ người thật và hồ sơ bộ sinh, và câu hỏi là tỉ lệ
nhiễm cùng hồ sơ người thật khôi phục được tới đâu từ số đếm tổng hợp.

Lấy cảm hứng từ abstract của arXiv:2612.40361, *"Mining Community Profiles
in LLM-Contaminated Social Data"* (Dong Duc Anh Nguyen, Trinh Pham, Minh
Hieu Nguyen, Hongzhi Yin, Thanh Tam Nguyen, Quoc Viet Hung Nguyen, Jun Jo,
nộp 24/12/2026, accepted WSDM 2027): số đếm chủ đề tổng hợp thường không
xác định được tỉ lệ bài LLM vì nhiều hỗn hợp người–LLM khác nhau cho cùng
một quan sát; MCP-LLM dùng tỉ số theo từng chủ đề so với mẫu bộ sinh độc
lập để lấy đúng khoảng tỉ lệ nhiễm tương thích, khôi phục hồ sơ tại đầu
trên của khoảng bằng nghịch đảo vô hướng; mẫu bộ sinh là cần thiết, đầu
trên là chính xác khi có chủ đề không có bài người, ngược lại nó nói quá
tỉ lệ; trên 70 cộng đồng tiêm LLM tổng hợp, lỗi hồ sơ giảm 16,7–18,4% so
với phương án tổng hợp mạnh nhất.

**Lab này không tái lập mô hình, chứng minh hay số đo của bài báo** (chỉ
đọc abstract). Nó tự hình thức hoá các cơ chế mà abstract mô tả trên lưới
hữu tỉ nhỏ, liệt kê toàn bộ (census, không ngẫu nhiên).

## Thiết lập đồ chơi

- $K$ chủ đề; hồ sơ người $h$, hồ sơ bộ sinh $g$, tỉ lệ nhiễm $a$;
  quan sát $o = (1-a)h + ag$, mọi thứ là phân phối trên simplex.
- Biết $o$ và $g$: $a$ khả thi iff $o_i - ag_i \ge 0$ mọi $i$, tức
  $a \le a_{\max} = \min_{g_i>0} o_i/g_i$. Khoảng tương thích là
  $[0, a_{\max}]$; tại mỗi $a$ khả thi, hồ sơ khôi phục
  $h(a) = (o-ag)/(1-a)$ là duy nhất.
- Sai số hồ sơ đo bằng khoảng cách biến thiên toàn phần (TV).

## Phát hiện chính (exact, kiểm chứng bằng test + benchmark)

1. **Không nhận dạng được là cấu trúc, không phải nhiễu**: $g=(1/2,1/3,1/6)$,
   $h=(1/2,1/2,0)$, $a=1/4$ cho $o=(1/2,11/24,1/24)$; cùng $o$ đó cũng do
   $a'=0$ (hồ sơ người = chính $o$) và $a'=1/8$ sinh ra. Chỉ đầu trên
   $a_{\max}=1/4$ là bị chặn bởi dữ liệu; mọi $a$ nhỏ hơn đều tương thích.
2. **Nói quá của đầu trên có công thức đóng**:
   $a_{\max}-a = (1-a)\min_{g_i>0} h_i/g_i$ — chính xác iff có chủ đề
   "neo" $h_i=0$, $g_i>0$. Census $K=3$, lưới mẫu số 4 (45 cặp $h,g$ với
   $g$ đủ support): đầu trên chính xác 36/45 = 80% ở mọi $a$; nói quá
   trung bình $3/25$ tại $a=1/10$, $1/10$ tại $a=1/4$, $1/15$ tại
   $a=1/2$ — càng nhiễm nặng, khoảng càng hẹp tuyệt đối nhưng hồ sơ
   người càng ít thông tin.
3. **Khôi phục tại đầu trên thắng hồ sơ ngây thơ ($a=0$) đúng khi có
   neo**: census lưới mẫu số 6, $a=1/4$ (270 cặp): thắng 180, thua 90,
   hoà 0, và 180 ca thắng trùng hệt 180 ca đầu trên chính xác. Không neo
   thì khôi phục đầu trên *tệ hơn* không làm gì, dù TV trung bình vẫn
   thấp hơn (0,083 so với 0,104) nhờ ca neo kéo xuống. Đây là mặt trái
   của quy tắc chọn đầu trên mà abstract không nêu.
4. **Hồ sơ người càng giống bộ sinh, nhận dạng càng sụp**: $h=g$ cho
   $a_{\max}=1$ (mất trắng); $TV(h,g)=1/10$ vẫn cho $a_{\max}=4/5$ khi
   $a$ thật $=1/5$; cùng $TV=1/5$ nhưng có neo thì $a_{\max}=1/5$ chính
   xác. Độ giống tổng thể không quyết định — chủ đề neo mới quyết định.
5. **Thêm chủ đề chỉ giúp chậm**: $g$ đều, $h$ dồn $1/2$ vào một chủ đề,
   $a=1/4$: nói quá $9/16$ ($K=3$) → $1/2$ ($K=4$) → $9/20$ ($K=6$) →
   $5/12$ ($K=10$). Không neo thì tăng $K$ không cứu được; có neo thì
   chính xác ngay từ $K=3$.
6. **Mẫu bộ sinh sai lệch phá vỡ coverage nhưng không phá hồ sơ**: ba
   $g$ mẫu sai ($TV$ tới $g$ thật $1/6$, $2/15$, $1/3$) đều cho
   $a_{\max}$ hụt dưới $a$ thật $1/4$ ($1/8$, $5/24$, $1/12$) — khoảng
   $[0,a_{\max}]$ không còn chứa sự thật — nhưng hồ sơ khôi phục vẫn
   cách $h$ thật chưa tới $1/20$ TV. Khoảng là thứ mong manh, điểm
   khôi phục bền hơn.
7. **Mẫu hữu hạn làm khoảng hụt khoảng một nửa số lần**: mẫu bộ sinh
   $n=12$ (exact multinomial): $P(a_{\max}\text{ hụt}\mid\text{đủ
   support}) \approx 36\%$, $n=60$ vẫn $\approx 42\%$; số đếm quan sát
   hữu hạn với $g$ biết chính xác: hụt 42,7% ($n=20$), 49,9% ($n=40$),
   59,6% ($n=100$) trong khi $E[a_{\max}-a]\to 0$. Min của các tỉ số ồn
   lệch xuống có hệ thống — khoảng "exact" của mô hình quần thể cần
   nới ra khi đếm bằng mẫu, và nới bao nhiêu không suy ra từ độ lệch
   trung bình.
8. **Gộp chủ đề chỉ làm yếu nhận dạng**: gộp hai chủ đề đầu của $K=3$
   (census 45 cặp): $a_{\max}$ tăng nghiêm ngặt ở 22/45 cặp, không bao
   giờ giảm, khoảng cách trung bình $2/9$. Taxonomy chủ đề thô hơn =
   khoảng rộng hơn, đơn điệu.
9. **Chia sẻ tỉ lệ giữa các cộng đồng siết chặt**: ba cộng đồng cùng $g$,
   cùng $a=1/4$: $a_{\max}$ riêng $(1/4, 3/4, 7/10)$, nhưng ràng buộc
   $a$ chung cho $a_{\max}=1/4$ chính xác — cộng đồng có neo "cho mượn"
   nhận dạng cho các cộng đồng còn lại, *nếu* giả định $a$ chung đúng.
10. **Chặn dưới cần giả định thêm**: không giả định thì cận dưới là 0.
    Nếu biết mọi chủ đề người $\le$ cap: ví dụ $o=(3/5,1/4,3/20)$,
    $a_{\max}=3/4$; cap $1/2$ cho $a\ge 1/3$, cap $2/5$ (đúng max của
    $h$ thật) cho $a\ge 1/2$ chính xác. Khoảng hai phía là mua bằng
    giả định về hồ sơ người.
11. **Không có mẫu bộ sinh thì không nhận dạng được gì**: với $g=o$,
    $h=o$, mọi $a\in\{0,1/2,9/10\}$ đều tái tạo đúng $o$ — khớp khẳng
    định "mẫu là cần thiết" của abstract ở dạng cực đoan nhất.

## Chạy

```bash
python3 -m unittest discover tests -v   # 16 test
python3 benchmarks/bench.py             # 13 bảng census exact
```

Thư viện chuẩn thuần, không phụ thuộc ngoài.

## English summary

Exact rational toy model of partial identification for LLM-contaminated
community profiles (arXiv:2612.40361, abstract only). Observed profile
$o=(1-a)h+ag$; given $o$ and generator profile $g$, the compatible
contamination shares form $[0, a_{\max}]$ with
$a_{\max}=\min_i o_i/g_i$, and the upper end overstates $a$ by exactly
$(1-a)\min_i h_i/g_i$ — exact iff an anchor topic has $h_i=0$. Census
($K=3$, denominator-6 grid): upper-end reconstruction beats the naive
observed profile exactly in the 180/270 anchor cases and loses in all
90 others. Similar human/generator profiles collapse identification
($h=g \Rightarrow a_{\max}=1$); more topics help only slowly without an
anchor; mismatched or finite generator samples break interval coverage
(~36–60% miss rates, exact multinomial) while barely hurting the
reconstructed profile; merging topics monotonically weakens
identification (mean gap $2/9$); a shared share across communities
lets an anchored community identify the rest; a lower bound requires
an extra cap assumption on the human profile. 16 tests, 13 exact
census tables, standard library only.

## Giấy phép

MIT — xem `LICENSE`.
