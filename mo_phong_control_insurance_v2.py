# -*- coding: utf-8 -*-
"""
MO PHONG CONTROL - INSURANCE TREN DU LIEU VCDB

Cau truc thu muc:
DulieuVCDB/
    mo_phong_control_insurance.py
    16_kich_ban.csv
    Control/du_lieu_control.csv
    Insurance/du_lieu_bao_hiem.csv
    VCDB_213_dulieu/vcdb_du_lieu_da_quy_doi_usd.csv

Cai dat:
    python -m pip install pandas numpy

Chay:
    python mo_phong_control_insurance.py

Chuong trinh doc truc tiep 16 phuong an tu file 16_kich_ban.csv.
Khong tu tao lai bang 16 phuong an.
"""

from pathlib import Path
import math
import sys

import numpy as np
import pandas as pd


# ============================================================
# 1. CAU HINH MO PHONG
# ============================================================
SO_LAN_MO_PHONG = 10_000
RANDOM_SEED = 42
MUC_TIN_CAY = 0.95

# Tan suat su co ky vong (su co/nam).
# Day la gia dinh mo phong, khong phai tan suat suy ra truc tiep
# tu 213 dong du lieu VCDB.
KICH_BAN_TAN_SUAT = {
    "Thap": 0.5,
    "Co_so": 1.0,
    "Cao": 2.0,
}

TEN_THU_MUC_KET_QUA = "KetQuaMoPhong"


# ============================================================
# 2. CAC HAM HO TRO
# ============================================================
def tim_file_trong_thu_muc(ten_file: str, thu_muc_goc: Path) -> Path:
    """Tim mot file theo ten trong thu muc du an va cac thu muc con."""
    bo_qua = {".venv", "venv", "env", "__pycache__", TEN_THU_MUC_KET_QUA}
    ket_qua = []

    for duong_dan in thu_muc_goc.rglob(ten_file):
        if any(part in bo_qua for part in duong_dan.parts):
            continue
        if duong_dan.is_file():
            ket_qua.append(duong_dan)

    if not ket_qua:
        raise FileNotFoundError(
            f"Khong tim thay file '{ten_file}'. "
            "Hay kiem tra ten file va dat file trong thu muc du an."
        )

    ket_qua.sort(key=lambda p: (len(p.parts), str(p).lower()))
    if len(ket_qua) > 1:
        print(
            f"[CANH BAO] Tim thay nhieu file '{ten_file}'. "
            f"Su dung file: {ket_qua[0]}"
        )
    return ket_qua[0]


def doc_csv(duong_dan: Path) -> pd.DataFrame:
    """Doc CSV co BOM hoac UTF-8 thong thuong."""
    try:
        return pd.read_csv(duong_dan, encoding="utf-8-sig")
    except UnicodeDecodeError:
        return pd.read_csv(duong_dan, encoding="utf-8")


def kiem_tra_cot(df: pd.DataFrame, cac_cot: list[str], ten_bang: str) -> None:
    thieu = [cot for cot in cac_cot if cot not in df.columns]
    if thieu:
        raise ValueError(
            f"Bang '{ten_bang}' thieu cot: {thieu}.\n"
            f"Cac cot hien co: {list(df.columns)}"
        )


def kiem_tra_ty_le(series: pd.Series, ten_cot: str) -> None:
    if series.isna().any() or (~series.between(0, 1)).any():
        raise ValueError(
            f"Cot '{ten_cot}' phai co gia tri tu 0 den 1 va khong duoc de trong."
        )


def tinh_cvar(gia_tri: np.ndarray, muc_tin_cay: float) -> float:
    """CVaR/Expected Shortfall: trung binh cua nhom ket qua xau nhat."""
    so_mau_duoi = max(1, math.ceil((1 - muc_tin_cay) * len(gia_tri)))
    nhom_xau_nhat = np.partition(
        gia_tri, len(gia_tri) - so_mau_duoi
    )[-so_mau_duoi:]
    return float(np.mean(nhom_xau_nhat))


def dinh_dang_tien(so_tien: float) -> str:
    return f"{so_tien:,.2f} USD"


# ============================================================
# 3. DOC VA KIEM TRA CAC FILE DAU VAO
# ============================================================
def doc_va_kiem_tra_du_lieu(thu_muc_goc: Path):
    file_control = tim_file_trong_thu_muc("du_lieu_control.csv", thu_muc_goc)
    file_bao_hiem = tim_file_trong_thu_muc("du_lieu_bao_hiem.csv", thu_muc_goc)
    file_vcdb = tim_file_trong_thu_muc(
        "vcdb_du_lieu_da_quy_doi_usd.csv", thu_muc_goc
    )
    file_phuong_an = tim_file_trong_thu_muc("16_kich_ban.csv", thu_muc_goc)

    control = doc_csv(file_control)
    bao_hiem = doc_csv(file_bao_hiem)
    vcdb = doc_csv(file_vcdb)
    phuong_an = doc_csv(file_phuong_an)

    kiem_tra_cot(
        control,
        ["Ma_kiem_soat", "Ten_muc_kiem_soat", "chi_phi_nam_USD", "Ty_le_giam"],
        "Control",
    )
    kiem_tra_cot(
        bao_hiem,
        [
            "Ma bao hiem",
            "Ten goi bao hiem",
            "Ty le bao hiem",
            "Muc khau tru (USD)",
            "Han muc chi tra (USD)",
            "Ty le phu phi",
        ],
        "Insurance",
    )
    kiem_tra_cot(vcdb, ["incident_id", "overall_amount"], "VCDB")
    kiem_tra_cot(
        phuong_an,
        [
            "Ma_phuong_an",
            "Ten_phuong_an",
            "Nhom_phuong_an",
            "Ma_kiem_soat",
            "Ma_bao_hiem",
            "Chi_phi_kiem_soat_nam_USD",
            "Ty_le_giam_ton_that",
            "Ty_le_bao_hiem",
            "Muc_khau_tru_USD",
            "Han_muc_chi_tra_USD",
            "Ty_le_phu_phi",
        ],
        "16_kich_ban",
    )

    # Chuyen cac cot tinh toan sang dang so.
    cot_so_control = ["chi_phi_nam_USD", "Ty_le_giam"]
    cot_so_bao_hiem = [
        "Ty le bao hiem",
        "Muc khau tru (USD)",
        "Han muc chi tra (USD)",
        "Ty le phu phi",
    ]
    cot_so_phuong_an = [
        "Chi_phi_kiem_soat_nam_USD",
        "Ty_le_giam_ton_that",
        "Ty_le_bao_hiem",
        "Muc_khau_tru_USD",
        "Han_muc_chi_tra_USD",
        "Ty_le_phu_phi",
    ]

    for cot in cot_so_control:
        control[cot] = pd.to_numeric(control[cot], errors="coerce")
    for cot in cot_so_bao_hiem:
        bao_hiem[cot] = pd.to_numeric(bao_hiem[cot], errors="coerce")
    for cot in cot_so_phuong_an:
        phuong_an[cot] = pd.to_numeric(phuong_an[cot], errors="coerce")
    vcdb["overall_amount"] = pd.to_numeric(vcdb["overall_amount"], errors="coerce")

    if control[cot_so_control].isna().any().any():
        raise ValueError("File Control co gia tri trong hoac khong phai so.")
    if bao_hiem[cot_so_bao_hiem].isna().any().any():
        raise ValueError("File Insurance co gia tri trong hoac khong phai so.")
    if phuong_an[cot_so_phuong_an].isna().any().any():
        raise ValueError("File 16_kich_ban co gia tri trong hoac khong phai so.")

    kiem_tra_ty_le(control["Ty_le_giam"], "Ty_le_giam")
    kiem_tra_ty_le(bao_hiem["Ty le bao hiem"], "Ty le bao hiem")
    kiem_tra_ty_le(bao_hiem["Ty le phu phi"], "Ty le phu phi")
    kiem_tra_ty_le(phuong_an["Ty_le_giam_ton_that"], "Ty_le_giam_ton_that")
    kiem_tra_ty_le(phuong_an["Ty_le_bao_hiem"], "Ty_le_bao_hiem")
    kiem_tra_ty_le(phuong_an["Ty_le_phu_phi"], "Ty_le_phu_phi")

    if (control["chi_phi_nam_USD"] < 0).any():
        raise ValueError("Chi phi Control khong duoc am.")
    if (bao_hiem[["Muc khau tru (USD)", "Han muc chi tra (USD)"]] < 0).any().any():
        raise ValueError("Muc khau tru va han muc chi tra khong duoc am.")
    if (phuong_an[[
        "Chi_phi_kiem_soat_nam_USD",
        "Muc_khau_tru_USD",
        "Han_muc_chi_tra_USD",
    ]] < 0).any().any():
        raise ValueError("Chi phi, muc khau tru va han muc chi tra khong duoc am.")

    # Loai cac dong VCDB khong co so tien ton that hop le.
    so_dong_vcdb_ban_dau = len(vcdb)
    vcdb = vcdb.dropna(subset=["overall_amount"]).copy()
    vcdb = vcdb[vcdb["overall_amount"] >= 0].copy()
    if vcdb.empty:
        raise ValueError("Khong co su co VCDB nao co overall_amount hop le.")
    if len(vcdb) < so_dong_vcdb_ban_dau:
        print(
            f"[CANH BAO] Da bo {so_dong_vcdb_ban_dau - len(vcdb)} dong VCDB "
            "vi thieu hoac co ton that am."
        )

    # Kiem tra tinh duy nhat va so luong 16 phuong an.
    if control["Ma_kiem_soat"].duplicated().any():
        raise ValueError("Ma_kiem_soat trong file Control bi trung.")
    if bao_hiem["Ma bao hiem"].duplicated().any():
        raise ValueError("Ma bao hiem trong file Insurance bi trung.")
    if phuong_an["Ma_phuong_an"].duplicated().any():
        raise ValueError("Ma_phuong_an trong file 16_kich_ban bi trung.")
    if len(phuong_an) != 16:
        raise ValueError(
            f"File 16_kich_ban.csv dang co {len(phuong_an)} dong; "
            "chuong trinh dang duoc cau hinh cho 16 phuong an."
        )

    # Ma trong bang kich ban phai ton tai trong hai bang Control va Insurance.
    ma_control_hop_le = set(control["Ma_kiem_soat"].astype(str))
    ma_bao_hiem_hop_le = set(bao_hiem["Ma bao hiem"].astype(str))
    if not set(phuong_an["Ma_kiem_soat"].astype(str)).issubset(ma_control_hop_le):
        raise ValueError("16_kich_ban co ma Control khong ton tai trong file Control.")
    if not set(phuong_an["Ma_bao_hiem"].astype(str)).issubset(ma_bao_hiem_hop_le):
        raise ValueError("16_kich_ban co ma Insurance khong ton tai trong file Insurance.")

    # Kiem tra cac thong so sao chep trong 16_kich_ban co khop file goc khong.
    control_lookup = control.set_index("Ma_kiem_soat")
    insurance_lookup = bao_hiem.set_index("Ma bao hiem")
    for _, pa in phuong_an.iterrows():
        c = control_lookup.loc[pa["Ma_kiem_soat"]]
        ins = insurance_lookup.loc[pa["Ma_bao_hiem"]]

        cap_so_sanh = [
            (pa["Chi_phi_kiem_soat_nam_USD"], c["chi_phi_nam_USD"], "chi phi Control"),
            (pa["Ty_le_giam_ton_that"], c["Ty_le_giam"], "ty le giam ton that"),
            (pa["Ty_le_bao_hiem"], ins["Ty le bao hiem"], "ty le bao hiem"),
            (pa["Muc_khau_tru_USD"], ins["Muc khau tru (USD)"], "muc khau tru"),
            (pa["Han_muc_chi_tra_USD"], ins["Han muc chi tra (USD)"], "han muc chi tra"),
            (pa["Ty_le_phu_phi"], ins["Ty le phu phi"], "ty le phu phi"),
        ]
        for gia_tri_kich_ban, gia_tri_goc, ten_thong_so in cap_so_sanh:
            if not np.isclose(gia_tri_kich_ban, gia_tri_goc, rtol=1e-9, atol=1e-9):
                raise ValueError(
                    f"Thong so '{ten_thong_so}' cua {pa['Ma_phuong_an']} "
                    "khong khop voi file Control/Insurance goc."
                )

    print("\n========== KIEM TRA DU LIEU ==========")
    print(f"So muc Control: {len(control)}")
    print(f"So goi Insurance: {len(bao_hiem)}")
    print(f"So phuong an doc tu 16_kich_ban.csv: {len(phuong_an)}")
    print(f"So su co VCDB hop le: {len(vcdb)}")
    print(f"Trung vi ton that VCDB: {dinh_dang_tien(vcdb['overall_amount'].median())}")
    print(f"Ton that lon nhat VCDB: {dinh_dang_tien(vcdb['overall_amount'].max())}")
    print("Chuong trinh su dung truc tiep 16_kich_ban.csv, khong tao lai phuong an.")

    return vcdb, phuong_an


# ============================================================
# 4. TINH TON THAT CHO TUNG SU CO VA TUNG PHUONG AN
# ============================================================
def tinh_ton_that_tung_su_co(
    vcdb: pd.DataFrame, phuong_an: pd.DataFrame
) -> pd.DataFrame:
    cac_bang = []
    ton_that_goc = vcdb["overall_amount"].to_numpy(dtype=float)

    for _, pa in phuong_an.iterrows():
        ton_that_sau_control = ton_that_goc * (1 - pa["Ty_le_giam_ton_that"])

        ton_that_vuot_khau_tru = np.maximum(
            ton_that_sau_control - pa["Muc_khau_tru_USD"], 0
        )
        tien_bao_hiem_chi_tra = np.minimum(
            ton_that_vuot_khau_tru * pa["Ty_le_bao_hiem"],
            pa["Han_muc_chi_tra_USD"],
        )
        ton_that_giu_lai = ton_that_sau_control - tien_bao_hiem_chi_tra

        bang = pd.DataFrame(
            {
                "Ma_phuong_an": pa["Ma_phuong_an"],
                "Ten_phuong_an": pa["Ten_phuong_an"],
                "incident_id": vcdb["incident_id"].to_numpy(),
                "incident_year": vcdb["incident_year"].to_numpy()
                if "incident_year" in vcdb.columns else np.nan,
                "actions": vcdb["actions"].to_numpy()
                if "actions" in vcdb.columns else "",
                "Ton_that_ban_dau_USD": ton_that_goc,
                "Ton_that_sau_Control_USD": ton_that_sau_control,
                "Bao_hiem_chi_tra_USD": tien_bao_hiem_chi_tra,
                "Ton_that_doanh_nghiep_giu_lai_USD": ton_that_giu_lai,
            }
        )
        cac_bang.append(bang)

    return pd.concat(cac_bang, ignore_index=True)


# ============================================================
# 5. MO PHONG MONTE CARLO
# ============================================================
def chay_monte_carlo(
    vcdb: pd.DataFrame,
    phuong_an: pd.DataFrame,
    so_lan: int,
    seed: int,
    kich_ban_tan_suat: dict[str, float],
):
    rng = np.random.default_rng(seed)
    mau_ton_that = vcdb["overall_amount"].to_numpy(dtype=float)
    so_su_co_vcdb = len(mau_ton_that)

    ket_qua_tong_hop = []
    ket_qua_chi_tiet = []

    print("\n========== BAT DAU MO PHONG MONTE CARLO ==========")
    print(f"So lan mo phong moi kich ban/phuong an: {so_lan:,}")
    print(f"Random Seed: {seed}")
    print(f"So phuong an: {len(phuong_an)}")

    for ten_kich_ban, tan_suat_nam in kich_ban_tan_suat.items():
        if tan_suat_nam < 0:
            raise ValueError(f"Tan suat cua kich ban '{ten_kich_ban}' khong duoc am.")

        # So su co hang nam duoc mo phong theo phan phoi Poisson.
        so_su_co_moi_nam = rng.poisson(lam=tan_suat_nam, size=so_lan)
        ma_lan_mo_phong = np.repeat(
            np.arange(1, so_lan + 1), so_su_co_moi_nam
        )

        # Lay mau co hoan lai tu phan bo ton that VCDB.
        # Mot mau su co duoc dung chung cho 16 phuong an trong cung kich ban.
        tong_so_su_co_duoc_lay = int(so_su_co_moi_nam.sum())
        chi_so_mau = rng.integers(
            0, so_su_co_vcdb, size=tong_so_su_co_duoc_lay
        )
        ton_that_duoc_lay = mau_ton_that[chi_so_mau]

        print(
            f"Dang xu ly kich ban tan suat '{ten_kich_ban}' "
            f"({tan_suat_nam} su co/nam)..."
        )

        for _, pa in phuong_an.iterrows():
            ty_le_giam = float(pa["Ty_le_giam_ton_that"])
            ty_le_bao_hiem = float(pa["Ty_le_bao_hiem"])
            muc_khau_tru = float(pa["Muc_khau_tru_USD"])
            han_muc = float(pa["Han_muc_chi_tra_USD"])
            phu_phi = float(pa["Ty_le_phu_phi"])

            # Uoc tinh phi bao hiem nam tu ton that boi thuong ky vong.
            ton_that_sau_control_tat_ca = mau_ton_that * (1 - ty_le_giam)
            tien_boi_thuong_tat_ca = np.minimum(
                np.maximum(ton_that_sau_control_tat_ca - muc_khau_tru, 0)
                * ty_le_bao_hiem,
                han_muc,
            )
            phi_bao_hiem_nam = (
                tan_suat_nam
                * float(np.mean(tien_boi_thuong_tat_ca))
                * (1 + phu_phi)
            )

            # Tinh tien boi thuong va ton that giu lai cho cac su co duoc lay mau.
            ton_that_sau_control = ton_that_duoc_lay * (1 - ty_le_giam)
            tien_bao_hiem_chi_tra = np.minimum(
                np.maximum(ton_that_sau_control - muc_khau_tru, 0)
                * ty_le_bao_hiem,
                han_muc,
            )
            ton_that_giu_lai = ton_that_sau_control - tien_bao_hiem_chi_tra

            # Cong don ton that theo tung nam mo phong.
            tong_ton_that_goc_nam = np.bincount(
                ma_lan_mo_phong,
                weights=ton_that_duoc_lay,
                minlength=so_lan + 1,
            )[1:]
            tong_ton_that_sau_control_nam = np.bincount(
                ma_lan_mo_phong,
                weights=ton_that_sau_control,
                minlength=so_lan + 1,
            )[1:]
            tong_bao_hiem_chi_tra_nam = np.bincount(
                ma_lan_mo_phong,
                weights=tien_bao_hiem_chi_tra,
                minlength=so_lan + 1,
            )[1:]
            tong_ton_that_giu_lai_nam = np.bincount(
                ma_lan_mo_phong,
                weights=ton_that_giu_lai,
                minlength=so_lan + 1,
            )[1:]

            chi_phi_control_nam = float(pa["Chi_phi_kiem_soat_nam_USD"])

            # Tong chi phi = chi phi Control + phi bao hiem + ton that giu lai.
            tong_chi_phi_nam = (
                chi_phi_control_nam
                + phi_bao_hiem_nam
                + tong_ton_that_giu_lai_nam
            )

            var_ton_that = float(
                np.quantile(
                    tong_ton_that_giu_lai_nam,
                    MUC_TIN_CAY,
                    method="higher",
                )
            )
            cvar_ton_that = tinh_cvar(
                tong_ton_that_giu_lai_nam, MUC_TIN_CAY
            )
            var_tong_chi_phi = float(
                np.quantile(
                    tong_chi_phi_nam,
                    MUC_TIN_CAY,
                    method="higher",
                )
            )
            cvar_tong_chi_phi = tinh_cvar(
                tong_chi_phi_nam, MUC_TIN_CAY
            )

            ket_qua_tong_hop.append(
                {
                    "Kich_ban_tan_suat": ten_kich_ban,
                    "Tan_suat_su_co_gia_dinh_nam": tan_suat_nam,
                    "Ma_phuong_an": pa["Ma_phuong_an"],
                    "Ten_phuong_an": pa["Ten_phuong_an"],
                    "Nhom_phuong_an": pa["Nhom_phuong_an"],
                    "Chi_phi_kiem_soat_nam_USD": chi_phi_control_nam,
                    "Phi_bao_hiem_nam_USD": phi_bao_hiem_nam,
                    "Ky_vong_ton_that_giu_lai_nam_USD": float(
                        np.mean(tong_ton_that_giu_lai_nam)
                    ),
                    "Ky_vong_tien_bao_hiem_chi_tra_nam_USD": float(
                        np.mean(tong_bao_hiem_chi_tra_nam)
                    ),
                    "Ky_vong_tong_chi_phi_nam_USD": float(
                        np.mean(tong_chi_phi_nam)
                    ),
                    "VaR95_ton_that_giu_lai_nam_USD": var_ton_that,
                    "CVaR95_ton_that_giu_lai_nam_USD": cvar_ton_that,
                    "VaR95_tong_chi_phi_nam_USD": var_tong_chi_phi,
                    "CVaR95_tong_chi_phi_nam_USD": cvar_tong_chi_phi,
                }
            )

            ket_qua_chi_tiet.append(
                pd.DataFrame(
                    {
                        "Kich_ban_tan_suat": ten_kich_ban,
                        "Tan_suat_su_co_gia_dinh_nam": tan_suat_nam,
                        "Ma_phuong_an": pa["Ma_phuong_an"],
                        "Lan_mo_phong": np.arange(1, so_lan + 1),
                        "So_su_co": so_su_co_moi_nam,
                        "Tong_ton_that_goc_USD": tong_ton_that_goc_nam,
                        "Tong_ton_that_sau_Control_USD": tong_ton_that_sau_control_nam,
                        "Tong_bao_hiem_chi_tra_USD": tong_bao_hiem_chi_tra_nam,
                        "Tong_ton_that_giu_lai_USD": tong_ton_that_giu_lai_nam,
                        "Chi_phi_kiem_soat_nam_USD": chi_phi_control_nam,
                        "Phi_bao_hiem_nam_USD": phi_bao_hiem_nam,
                        "Tong_chi_phi_nam_USD": tong_chi_phi_nam,
                    }
                )
            )

    tong_hop = pd.DataFrame(ket_qua_tong_hop)
    tong_hop["Xep_hang_chi_phi_ky_vong"] = (
        tong_hop.groupby("Kich_ban_tan_suat")[
            "Ky_vong_tong_chi_phi_nam_USD"
        ]
        .rank(method="min", ascending=True)
        .astype(int)
    )
    tong_hop = tong_hop.sort_values(
        ["Kich_ban_tan_suat", "Xep_hang_chi_phi_ky_vong", "Ma_phuong_an"]
    )

    chi_tiet = pd.concat(ket_qua_chi_tiet, ignore_index=True)
    return tong_hop, chi_tiet


# ============================================================
# 6. CHUONG TRINH CHINH
# ============================================================
def main() -> None:
    thu_muc_goc = Path(__file__).resolve().parent
    thu_muc_ket_qua = thu_muc_goc / TEN_THU_MUC_KET_QUA
    thu_muc_ket_qua.mkdir(parents=True, exist_ok=True)

    try:
        vcdb, phuong_an = doc_va_kiem_tra_du_lieu(thu_muc_goc)

        # Luu lai bang kich ban da doc de xac nhan chuong trinh dung file cua nguoi dung.
        file_phuong_an = thu_muc_ket_qua / "01_bang_16_phuong_an_da_su_dung.csv"
        phuong_an.to_csv(file_phuong_an, index=False, encoding="utf-8-sig")

        ket_qua_su_co = tinh_ton_that_tung_su_co(vcdb, phuong_an)
        file_su_co = thu_muc_ket_qua / "02_ton_that_tung_su_co.csv"
        ket_qua_su_co.to_csv(file_su_co, index=False, encoding="utf-8-sig")

        tong_hop, chi_tiet = chay_monte_carlo(
            vcdb=vcdb,
            phuong_an=phuong_an,
            so_lan=SO_LAN_MO_PHONG,
            seed=RANDOM_SEED,
            kich_ban_tan_suat=KICH_BAN_TAN_SUAT,
        )

        file_tong_hop = (
            thu_muc_ket_qua / "03_tong_hop_ket_qua_monte_carlo.csv"
        )
        file_chi_tiet = (
            thu_muc_ket_qua / "04_chi_tiet_10000_lan_mo_phong.csv"
        )
        tong_hop.to_csv(file_tong_hop, index=False, encoding="utf-8-sig")
        chi_tiet.to_csv(file_chi_tiet, index=False, encoding="utf-8-sig")

        print("\n========== HOAN THANH ==========")
        print(f"Da doc va su dung {len(phuong_an)} phuong an tu 16_kich_ban.csv.")
        print(f"Da mo phong {SO_LAN_MO_PHONG:,} lan cho moi phuong an va moi kich ban.")
        print(f"Tong so dong chi tiet Monte Carlo: {len(chi_tiet):,}")
        print("\nCac file ket qua duoc luu tai:")
        print(f"1. {file_phuong_an}")
        print(f"2. {file_su_co}")
        print(f"3. {file_tong_hop}")
        print(f"4. {file_chi_tiet}")

        print("\nTop 5 phuong an co chi phi ky vong thap nhat trong kich ban Co_so:")
        top5 = tong_hop[
            tong_hop["Kich_ban_tan_suat"] == "Co_so"
        ].nsmallest(5, "Ky_vong_tong_chi_phi_nam_USD")
        print(
            top5[
                [
                    "Ma_phuong_an",
                    "Ten_phuong_an",
                    "Ky_vong_tong_chi_phi_nam_USD",
                    "VaR95_tong_chi_phi_nam_USD",
                    "CVaR95_tong_chi_phi_nam_USD",
                ]
            ].to_string(index=False)
        )

    except Exception as loi:
        print(f"\n[LOI] {loi}")
        print("Hay kiem tra ten file, ten cot va cau truc thu muc.")
        sys.exit(1)


if __name__ == "__main__":
    main()
