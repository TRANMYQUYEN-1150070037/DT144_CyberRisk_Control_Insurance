from pathlib import Path
import pandas as pd


SCRIPT_DIR = Path(__file__).resolve().parent
RATES_CSV = SCRIPT_DIR / "ty_gia_tien_te.csv"
INPUT_CSV = SCRIPT_DIR / "ketqua" / "vcdb_du_lieu_da_loc.csv"
OUTPUT_CSV = SCRIPT_DIR / "ketqua" / "vcdb_du_lieu_da_quy_doi_usd.csv"


def load_rates(rates_path: Path) -> dict[str, float]:
  """Đọc bảng tỷ giá (số đơn vị ngoại tệ trên 1 USD)."""
  df_rates = pd.read_csv(rates_path)
  rates = {}
  for _, row in df_rates.iterrows():
    curr = str(row["ma_tien_te"]).strip().upper()
    rate = float(row["ty_gia_quy_doi_sang_usd"])
    if curr and pd.notna(rate) and rate > 0:
      rates[curr] = rate
  return rates


def convert_amount(amount: float, rate: float) -> float:
  """Quy đổi từ ngoại tệ sang USD theo tỷ giá (ngoại tệ / USD)."""
  return round(float(amount) / float(rate), 4)


def convert_loss_amounts_str(loss_amounts_str: str, rate: float) -> str:
  """Quy đổi từng giá trị trong chuỗi 'loss_amounts' (phân tách bởi '; ')."""
  if pd.isna(loss_amounts_str) or not str(loss_amounts_str).strip():
    return ""
  parts = [p.strip() for p in str(loss_amounts_str).split(";")]
  converted = []
  for p in parts:
    val = float(p)
    converted.append(f"{convert_amount(val, rate):g}")
  return "; ".join(converted)


def convert_loss_details_str(
    loss_details_str: str, rate: float, target_curr: str = "USD"
) -> str:
  """Quy đổi chuỗi chi tiết dạng 'Variety: amount CURR | ...' sang đơn vị đích."""
  if pd.isna(loss_details_str) or not str(loss_details_str).strip():
    return ""
  items = [x.strip() for x in str(loss_details_str).split("|")]
  converted_items = []
  for item in items:
    if ":" not in item:
      converted_items.append(item)
      continue
    variety_part, val_part = item.split(":", 1)
    tokens = val_part.strip().split()
    if len(tokens) >= 2:
      amt_val = convert_amount(float(tokens[0]), rate)
      converted_items.append(f"{variety_part.strip()}: {amt_val:g} {target_curr}")
    else:
      converted_items.append(item)
  return " | ".join(converted_items)


def main():
  if not INPUT_CSV.exists():
    print(f"Không tìm thấy tệp dữ liệu đầu vào: {INPUT_CSV}")
    return
  if not RATES_CSV.exists():
    print(f"Không tìm thấy tệp tỷ giá: {RATES_CSV}")
    return

  rates = load_rates(RATES_CSV)
  df = pd.read_csv(INPUT_CSV)

  missing_rate_currencies = set()
  output_rows = []

  for _, row in df.iterrows():
    curr = str(row["currency_code"]).strip().upper()
    if curr not in rates:
      missing_rate_currencies.add(curr)
      continue

    rate = rates[curr]
    new_row = row.to_dict()

    # Giữ nguyên cấu trúc cột, cập nhật giá trị tiền tệ sang USD
    new_row["currency_code"] = "USD"
    new_row["overall_amount"] = convert_amount(row["overall_amount"], rate)
    new_row["loss_amounts"] = convert_loss_amounts_str(
        row["loss_amounts"], rate
    )
    new_row["loss_details"] = convert_loss_details_str(
        row["loss_details"], rate, target_curr="USD"
    )

    output_rows.append(new_row)

  OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
  df_out = pd.DataFrame(output_rows, columns=df.columns)
  df_out.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")

  print("=== HOÀN TẤT QUY ĐỔI TIỀN TỆ SANG USD ===")
  print(f"Số dòng đọc từ tệp đầu vào  : {len(df):,}")
  print(f"Số dòng xuất ra tệp USD      : {len(df_out):,}")
  if missing_rate_currencies:
    print(
        "Cảnh báo thiếu tỷ giá cho mã  :"
        f" {sorted(missing_rate_currencies)}"
    )
  print(f"Đã lưu tệp mới tại           : {OUTPUT_CSV}")


if __name__ == "__main__":
  main()