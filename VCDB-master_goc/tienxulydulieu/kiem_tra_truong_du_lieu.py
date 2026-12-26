import csv
import json
from collections import defaultdict
from pathlib import Path

# File nằm tại: VCDB-master/tienxulydulieu/phan_tich_truong_du_lieu.py
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent  # VCDB-master
DATA_DIR = BASE_DIR / "data" / "json" / "validated"
OUTPUT_CSV = SCRIPT_DIR / "ketqua" / "bao_cao_cau_truc_vcdb.csv"


def extract_fields(obj, prefix="", found=None):
  """Duyệt đệ quy cấu trúc JSON lồng nhau và ghi nhận các trường xuất hiện trong 1 tệp."""
  if found is None:
    found = {}

  if isinstance(obj, dict):
    for key, value in obj.items():
      path = f"{prefix}.{key}" if prefix else key
      extract_fields(value, path, found)

  elif isinstance(obj, list):
    if not obj:
      found.setdefault(prefix, ("list (empty)", "[]"))
    else:
      first_item = obj[0]
      if isinstance(first_item, (dict, list)):
        for item in obj:
          extract_fields(item, f"{prefix}[]", found)
      else:
        sample = str(obj[:3])[:80]
        found.setdefault(prefix, (f"list[{type(first_item).__name__}]", sample))
  else:
    type_name = "null" if obj is None else type(obj).__name__
    sample = str(obj).replace("\n", " ")[:80]
    found.setdefault(prefix, (type_name, sample))

  return found


def main():
  json_files = sorted(DATA_DIR.glob("*.json"))
  total_files = len(json_files)

  if total_files == 0:
    print(f"Không tìm thấy tệp JSON nào trong: {DATA_DIR}")
    return

  print(f"Đang quét {total_files:,} tệp JSON trong '{DATA_DIR}'...\n")

  field_counts = defaultdict(int)
  field_types = defaultdict(set)
  field_samples = {}
  error_files = []

  for file_path in json_files:
    try:
      with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

      fields_in_file = extract_fields(data)
      for path, (dtype, sample) in fields_in_file.items():
        field_counts[path] += 1
        field_types[path].add(dtype)
        if path not in field_samples and sample not in ("", "None", "[]"):
          field_samples[path] = sample

    except Exception as e:
      error_files.append((file_path.name, str(e)))

  sorted_fields = sorted(field_counts.keys())

  OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)

  with open(OUTPUT_CSV, "w", newline="", encoding="utf-8-sig") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow([
        "Duong_Dan_Truong",
        "So_File_Xuat_Hien",
        "Ty_Le_Bao_Phu",
        "Kieu_Du_Lieu",
        "Gia_Tri_Mau",
    ])
    for path in sorted_fields:
      count = field_counts[path]
      pct = round((count / total_files) * 100, 2)
      dtypes = ", ".join(sorted(field_types[path]))
      sample = field_samples.get(path, "")
      writer.writerow([path, count, f"{pct}%", dtypes, sample])

  print(f"Hoàn tất! Tổng số trường dữ liệu duy nhất: {len(sorted_fields)}")
  print(f"Đã lưu bảng thống kê tại: {OUTPUT_CSV}\n")
  print(f"{'TRƯỜNG DỮ LIỆU (TOP 25 PHỔ BIẾN NHẤT)':<45} | {'SỐ FILE':<8} | {'TỶ LỆ'}")
  print("-" * 70)

  top_fields = sorted(field_counts.items(), key=lambda x: x[1], reverse=True)[
      :25
  ]
  for path, count in top_fields:
    pct = (count / total_files) * 100
    print(f"{path:<45} | {count:<8} | {pct:6.2f}%")

  if error_files:
    print(f"\nCảnh báo: Có {len(error_files)} tệp lỗi định dạng JSON.")


if __name__ == "__main__":
  main()