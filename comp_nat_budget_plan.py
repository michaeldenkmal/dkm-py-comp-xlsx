from dataclasses import dataclass
from typing import List, Dict, Any

import pandas as pd

from dkm_comp_xlsx import pandas_diff_utils


@dataclass
class TBmdSaldoline:
    bmd_kto_nr:int
    bmd_kto_bez:str
    saldo_plan:float
    saldo_ist:float


def is_bmd_kto_nr(value:Any)->bool:
    if isinstance(value, int):
        return True
    return False


class BmdKtoCapt:
    bmt_kto_nr="bmt_kto_nr"
    bmd_kto_bez="bmd_kto_bez"
    saldo_plan="saldo_plan"
    saldo_ist ="saldo_ist"

def filter_kto_nr_only(df:pd.DataFrame)->pd.DataFrame:
    return df[df.apply(lambda row: is_bmd_kto_nr(row[0]), axis=1)]


def transform_raw_df_to_bmd_df(df:pd.DataFrame)->pd.DataFrame:
    # 🔹 3. Nur bestimmte Spalten übernehmen und gleich umbenennen
    # df2 = df[["A"]].rename(columns={"A":"SpalteX"})
    mapping = {df.columns[0]: "bmt_kto_nr", df.columns[1]: "bmd_kto_bez",
               df.columns[2]: "saldo_plan", df.columns[3]:"saldo_ist"
               }
    return df.rename(columns=mapping)


def lst_to_saldoline(row:List[Any])->TBmdSaldoline:
    return TBmdSaldoline(
        bmd_kto_nr=row[0],
        bmd_kto_bez=row[1],
        saldo_plan=row[2],
        saldo_ist=row[3]
    )


def data_frame_to_saldolines(df:pd.DataFrame)->List[TBmdSaldoline]:
    rows_as_lists = df.values.tolist()
    ret =[]
    for row in rows_as_lists:
       ret.append(lst_to_saldoline(row))
    return ret


def load_df(path: str) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name="Budget-Plan", dtype=object)
    filterd_df = filter_kto_nr_only(df)
    return filterd_df


def saldolines_to_map(sll:List[TBmdSaldoline])->Dict[int, TBmdSaldoline]:
    # key:value in
    return {sll.bmd_kto_nr: sll for sll in sll}


def start_compare(budget_file1:str, budget_file2:str):
    df1 = load_df(budget_file1)
    df2 = load_df(budget_file2)
    df_bmd1 = transform_raw_df_to_bmd_df(df1)
    df_bmd2 = transform_raw_df_to_bmd_df(df2)
    # jetzt alle Bmd nummer raus ziehen von df_bmd1
    same_bmd_ktos = pd.merge(df_bmd1, df_bmd2,how="inner",on=BmdKtoCapt.bmt_kto_nr)
    # missing_in_df2 = set(df1["id"]) - set(df2["id"])
    removed_keys = set(df_bmd1[BmdKtoCapt.bmt_kto_nr]) - set(df_bmd2[BmdKtoCapt.bmt_kto_nr])
    print(f"removed_keys in {budget_file2}")
    print(removed_keys)
    added_keys = set(df_bmd2[BmdKtoCapt.bmt_kto_nr]) - set(df_bmd1[BmdKtoCapt.bmt_kto_nr])
    print(f"added_keys: in {budget_file2}")
    print(added_keys)



#new_budget_file=r"\\synertl01\exchange\__mantis\1000\1900\1924\aktuelles_budget.xlsx"
#old_budget_file=r"\\synertl01\exchange\__mantis\1000\1900\1924\alte_Version_27.xlsx"

new_budget_file=r"\\synertl01\exchange\__mantis\1000\1900\1924\aktuelles_budget.xlsx"
old_budget_file=r"\\synertl01\exchange\__mantis\1000\1900\1924\budget_25_files\ss2002113100_27_3100.xlsx"


#start_compare(new_budget_file, old_budget_file)
start_compare(old_budget_file, new_budget_file)




