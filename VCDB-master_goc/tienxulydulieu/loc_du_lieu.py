from collections import Counter
import json
from pathlib import Path
import shutil
import pandas as pd

# Đặt file tại: VCDB-master/tienxulydulieu/loc_va_xuat_json_vcdb.py
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
DATA_DIR = BASE_DIR / "data" / "json" / "validated"

OUTPUT_DIR = SCRIPT_DIR / "ketqua"
OUTPUT_CSV = OUTPUT_DIR / "vcdb_du_lieu_da_loc.csv"
OUTPUT_JSON_DIR = OUTPUT_DIR / "json_hop_le"


def extract_actions(action_obj):
  """Trích xuất danh sách nhóm hành động hợp lệ từ trường 'action' của VERIS/VCDB."""
  if not isinstance(action_obj, dict):
    return []
  detected = []
  for category, details in action_obj.items():
    if category == "unknown":
      continue
    if isinstance(details, dict):
      has_info = any(
          v is not None and v != [] and v != "" for v in details.values()
      )
      if has_info:
        detected.append(category)
  return detected


def parse_valid_number(val):
  """Kiểm tra và chuyển giá trị số hợp lệ (loại trừ bool, None, NaN, số <= 0)."""
  if isinstance(val, bool) or val is None:
    return None
  try:
    num = float(val)
    if pd.isna(num) or num <= 0:
      return None
    return num
  except (ValueError, TypeError):
    return None


def parse_valid_currency(code):
  """Chuẩn hóa chữ hoa và kiểm tra định dạng mã tiền tệ ISO (3 ký tự chữ cái)."""
  if not isinstance(code, str):
    return None
  cleaned = code.strip().upper()
  if len(cleaned) == 3 and cleaned.isalpha():
    return cleaned
  return None


def main(clean_json_dir: bool = True):
  json_files = sorted(DATA_DIR.glob("*.json"))
  if not json_files:
    print(f"Không tìm thấy tệp JSON nào tại: {DATA_DIR}")
    return

  parse_errors = 0
  seen_ids = set()
  duplicate_dropped_count = 0
  duplicate_id_groups = set()

  missing_year_count = 0
  missing_loss_variety_count = 0
  missing_action_count = 0
  missing_currency_count = 0
  all_currency_counter = Counter()

  rows = []
  valid_json_sources = []

  for file_path in json_files:
    try:
      with open(file_path, "r", encoding="utf-8") as f:
        doc = json.load(f)
    except Exception:
      parse_errors += 1
      continue

    # 1. Kiểm tra tính duy nhất của incident_id
    incident_id = doc.get("incident_id")
    if not isinstance(incident_id, str) or not incident_id.strip():
      continue
    incident_id = incident_id.strip()

    if incident_id in seen_ids:
      duplicate_dropped_count += 1
      duplicate_id_groups.add(incident_id)
      continue
    seen_ids.add(incident_id)

    # 2. Kiểm tra các trường theo phạm vi nghiên cứu
    actions = extract_actions(doc.get("action"))
    has_action = len(actions) > 0
    if not has_action:
      missing_action_count += 1

    year_raw = doc.get("timeline", {}).get("incident", {}).get("year")
    year_valid = (
        int(year_raw)
        if isinstance(year_raw, (int, float))
        and not isinstance(year_raw, bool)
        and 1900 <= int(year_raw) <= 2100
        else None
    )
    if year_valid is None:
      missing_year_count += 1

    impact = doc.get("impact") if isinstance(doc.get("impact"), dict) else {}
    currency = parse_valid_currency(impact.get("iso_currency_code"))
    if currency is None:
      missing_currency_count += 1
    else:
      all_currency_counter[currency] += 1

    overall_amount = parse_valid_number(impact.get("overall_amount"))
    loss_list = (
        impact.get("loss") if isinstance(impact.get("loss"), list) else []
    )

    valid_losses = []
    has_any_variety = False
    for item in loss_list:
      if not isinstance(item, dict):
        continue
      variety = item.get("variety")
      if isinstance(variety, str) and variety.strip():
        has_any_variety = True
      amount = parse_valid_number(item.get("amount"))
      if isinstance(variety, str) and variety.strip() and amount is not None:
        valid_losses.append({
            "variety": variety.strip(),
            "amount": amount,
        })

    if not has_any_variety:
      missing_loss_variety_count += 1

    has_loss_value = (overall_amount is not None) or (len(valid_losses) > 0)
    if (
        has_action
        and year_valid is not None
        and currency is not None
        and valid_losses
        and has_loss_value
    ):
      effective_overall = (
          overall_amount
          if overall_amount is not None
          else sum(x["amount"] for x in valid_losses)
      )
      overall_source = (
          "impact.overall_amount" if overall_amount is not None else "sum_of_loss"
      )

      loss_varieties_str = "; ".join(x["variety"] for x in valid_losses)
      loss_amounts_str = "; ".join(f"{x['amount']:g}" for x in valid_losses)
      loss_details_str = " | ".join(
          f"{x['variety']}: {x['amount']:g} {currency}" for x in valid_losses
      )

      rows.append({
          "incident_id": incident_id,
          "source_file": file_path.name,
          "incident_year": year_valid,
          "actions": "; ".join(sorted(actions)),
          "currency_code": currency,
          "overall_amount": effective_overall,
          "overall_amount_source": overall_source,
          "loss_varieties": loss_varieties_str,
          "loss_amounts": loss_amounts_str,
          "loss_details": loss_details_str,
          "loss_count": len(valid_losses),
      })
      valid_json_sources.append(file_path)

  OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
  df = pd.DataFrame(rows)
  df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")

  # Xuất các tệp JSON hợp lệ
  if clean_json_dir and OUTPUT_JSON_DIR.exists():
    shutil.rmtree(OUTPUT_JSON_DIR)
  OUTPUT_JSON_DIR.mkdir(parents=True, exist_ok=True)

  exported_json_count = 0
  for src_path in valid_json_sources:
    dst_path = OUTPUT_JSON_DIR / src_path.name
    shutil.copy2(src_path, dst_path)
    exported_json_count += 1

  kept_from_duplicates = len(duplicate_id_groups)

  print("=== TÓM TẮT KẾT QUẢ LỌC & XUẤT DỮ LIỆU VCDB ===")
  print(f"Tổng tệp JSON quét được               : {len(json_files):,}")
  print(f"Tệp lỗi định dạng JSON                : {parse_errors:,}")
  print(f"Số bản ghi trùng bị loại bỏ           : {duplicate_dropped_count:,}")
  print(f"Số bản ghi lấy ra từ nhóm trùng lặp   : {kept_from_duplicates:,}")
  print(f"Số tệp không có dữ liệu năm           : {missing_year_count:,}")
  print(f"Số tệp không có loại tổn thất         : {missing_loss_variety_count:,}")
  print(f"Số tệp không có hành động             : {missing_action_count:,}")
  print(f"Số tệp không có đơn vị tiền tệ        : {missing_currency_count:,}")
  print(f"Số sự cố hợp lệ (CSV)                 : {len(df):,}")
  print(f"Số tệp JSON hợp lệ đã xuất            : {exported_json_count:,}")
  print(f"\nĐã lưu CSV tại                        : {OUTPUT_CSV}")
  print(f"Đã xuất thư mục JSON hợp lệ tại       : {OUTPUT_JSON_DIR}")


if __name__ == "__main__":
  main(clean_json_dir=True)